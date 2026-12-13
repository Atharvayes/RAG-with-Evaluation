
import os
import json
import asyncio
import copy
from typing import Optional, Type

from groq import Groq
from pydantic import BaseModel
from deepeval.models import DeepEvalBaseLLM


# =========================================================
# GROQ JSON SCHEMA COMPATIBILITY
# =========================================================

def make_groq_schema_compatible(schema):
    """
    Convert a Pydantic JSON schema into Groq-compatible
    strict JSON schema.

    Groq strict mode requires:
    - additionalProperties = False
    - Every property must be required.
    - Optional properties must explicitly allow null.
    """

    schema = copy.deepcopy(schema)

    def is_nullable(value):
        if value.get("type") == "null":
            return True

        if isinstance(value.get("type"), list):
            return "null" in value["type"]

        for option in value.get("anyOf", []):
            if option.get("type") == "null":
                return True

        return False

    def make_nullable(value):
        if is_nullable(value):
            return value

        return {
            "anyOf": [
                value,
                {"type": "null"}
            ]
        }

    def process(node):

        if isinstance(node, list):
            return [process(item) for item in node]

        if not isinstance(node, dict):
            return node

        node = {
            key: process(value)
            for key, value in node.items()
        }

        if node.get("type") == "object" or "properties" in node:

            properties = node.get("properties", {})

            original_required = set(
                node.get("required", [])
            )

            # Optional fields must allow null.
            for property_name, property_schema in properties.items():

                if property_name not in original_required:
                    properties[property_name] = make_nullable(
                        property_schema
                    )

            node["properties"] = properties

            # Groq strict mode requires all properties.
            if properties:
                node["required"] = list(properties.keys())

            node["additionalProperties"] = False

        return node

    return process(schema)


# =========================================================
# JSON PARSING
# =========================================================

def parse_json_output(output):

    if not output:
        raise ValueError("Groq returned an empty response.")

    output = output.strip()

    # Remove Markdown JSON fences if present.
    if output.startswith("```"):
        lines = output.splitlines()

        if lines and lines[0].startswith("```"):
            lines = lines[1:]

        if lines and lines[-1].strip() == "```":
            lines = lines[:-1]

        output = "\n".join(lines).strip()

    return json.loads(output)


# =========================================================
# GROQ JUDGE
# =========================================================

class GroqJudge(DeepEvalBaseLLM):

    def __init__(
        self,
        model: str = "openai/gpt-oss-20b",
        api_key: Optional[str] = None,
    ):

        self.model = model
        self.api_key = api_key or os.getenv("GROQ_API_KEY")

        if not self.api_key:
            raise ValueError(
                "GROQ_API_KEY is missing. "
                "Add it to your .env file."
            )

        self.client = Groq(api_key=self.api_key)

    # -----------------------------------------------------
    # Model information
    # -----------------------------------------------------

    def load_model(self):
        return self.client

    def get_model_name(self) -> str:
        return self.model

    def get_model(self):
        return self.client

    # -----------------------------------------------------
    # Groq API call
    # -----------------------------------------------------

    def _call_groq(self, messages, response_format=None):

        request_params = {
            "model": self.model,
            "messages": messages,
            "temperature": 0,
            "max_completion_tokens": 4096,
        }

        if response_format is not None:
            request_params["response_format"] = response_format

        response = self.client.chat.completions.create(
            **request_params
        )

        output = response.choices[0].message.content

        if not output:
            raise ValueError("Groq returned an empty response.")

        return output

    # -----------------------------------------------------
    # Validate Pydantic output
    # -----------------------------------------------------

    def _validate_output(self, output, schema):

        parsed = parse_json_output(output)

        if hasattr(schema, "model_validate"):
            return schema.model_validate(parsed)

        return schema(**parsed)

    # -----------------------------------------------------
    # Generate structured output
    # -----------------------------------------------------

    def generate(
        self,
        prompt: str,
        schema: Optional[Type[BaseModel]] = None,
    ):

        messages = [
            {
                "role": "user",
                "content": prompt,
            }
        ]

        # No structured schema requested.
        if schema is None:
            return self._call_groq(messages)

        json_schema = make_groq_schema_compatible(
            schema.model_json_schema()
        )

        strict_format = {
            "type": "json_schema",
            "json_schema": {
                "name": schema.__name__,
                "strict": True,
                "schema": json_schema,
            },
        }

        # =================================================
        # ATTEMPT 1: STRICT JSON SCHEMA
        # =================================================

        try:

            output = self._call_groq(
                messages,
                response_format=strict_format,
            )

            return self._validate_output(output, schema)

        except Exception as error:

            error_message = str(error)

            # Only fall back for structured-output validation
            # problems. Do not hide authentication or other API errors.
            schema_error = (
                "json_validate_failed" in error_message
                or "Generated JSON does not match" in error_message
            )

            if not schema_error:
                raise

            print(
                "[GroqJudge] Strict JSON schema validation failed. "
                "Switching to JSON object mode."
            )

        # =================================================
        # ATTEMPT 2: JSON OBJECT MODE
        # =================================================

        messages = [
            {
                "role": "user",
                "content": (
                    prompt
                    + "\n\nIMPORTANT OUTPUT REQUIREMENTS:\n"
                    + "Return valid JSON only.\n"
                    + "Follow the supplied Pydantic schema exactly.\n"
                    + "Every required field must be present.\n"
                    + "For every verdict object, include BOTH "
                    + "'verdict' and 'reason'.\n"
                    + "Never omit the reason field.\n"
                    + "Do not wrap the JSON in Markdown fences."
                ),
            }
        ]

        json_object_format = {
            "type": "json_object"
        }

        last_error = None

        # =================================================
        # RETRY VALIDATION UP TO 3 TIMES
        # =================================================

        for attempt in range(1, 4):

            try:

                output = self._call_groq(
                    messages,
                    response_format=json_object_format,
                )

                return self._validate_output(
                    output,
                    schema,
                )

            except Exception as error:

                last_error = error

                print(
                    f"[GroqJudge] JSON validation attempt "
                    f"{attempt}/3 failed: {error}"
                )

                messages.append({
                    "role": "assistant",
                    "content": (
                        output if "output" in locals()
                        else ""
                    ),
                })

                messages.append({
                    "role": "user",
                    "content": (
                        "Your previous response did not satisfy "
                        "the required JSON schema.\n"
                        f"Validation error: {error}\n"
                        "Generate a corrected JSON response. "
                        "Include every required field. "
                        "Every verdict must contain a reason."
                    ),
                })

        raise ValueError(
            "Groq failed to generate valid structured output "
            f"after 3 attempts. Last error: {last_error}"
        )

    # -----------------------------------------------------
    # Async generation
    # -----------------------------------------------------

    async def a_generate(
        self,
        prompt: str,
        schema: Optional[Type[BaseModel]] = None,
    ):

        return await asyncio.to_thread(
            self.generate,
            prompt,
            schema,
        )
