
# import streamlit as st


# import sys
# from pathlib import Path

# import streamlit as st


# # Add project root to Python path
# PROJECT_ROOT = Path(__file__).resolve().parent.parent

# if str(PROJECT_ROOT) not in sys.path:
#     sys.path.insert(0, str(PROJECT_ROOT))


# from RAGstructure.agent import ask



# # ---------------------------------------------------------
# # Page configuration
# # ---------------------------------------------------------

# st.set_page_config(
#     page_title="Citation-Aware RAG",
#     page_icon="📚",
#     layout="wide",
# )


# # ---------------------------------------------------------
# # UI
# # ---------------------------------------------------------

# st.title("📚 Citation-Aware RAG")
# st.caption(
#     "Ask questions about your indexed documents."
# )


# # ---------------------------------------------------------
# # Session state
# # ---------------------------------------------------------

# if "messages" not in st.session_state:
#     st.session_state.messages = []


# # ---------------------------------------------------------
# # Display previous messages
# # ---------------------------------------------------------

# for message in st.session_state.messages:

#     with st.chat_message(message["role"]):

#         if message["role"] == "user":

#             st.write(message["content"])

#         else:

#             st.markdown("### Response")

#             st.write(
#                 message["response"]
#             )

#             with st.expander(
#                 "Retrieved Context",
#                 expanded=False,
#             ):

#                 for index, context in enumerate(
#                     message["context"],
#                     start=1,
#                 ):

#                     st.markdown(
#                         f"**Context {index}**"
#                     )

#                     st.write(context)

#                     st.divider()

#             with st.expander(
#                 "Structured Output",
#                 expanded=False,
#             ):

#                 st.json({
#                     "response": message["response"],
#                     "context": message["context"],
#                 })


# # ---------------------------------------------------------
# # Question input
# # ---------------------------------------------------------

# question = st.chat_input(
#     "Ask a question about your documents..."
# )


# # ---------------------------------------------------------
# # Process question
# # ---------------------------------------------------------

# if question:

#     # Display user question.
#     st.session_state.messages.append({
#         "role": "user",
#         "content": question,
#     })

#     with st.chat_message("user"):
#         st.write(question)

#     # Generate answer.
#     with st.chat_message("assistant"):

#         with st.spinner(
#             "Searching documents and generating answer..."
#         ):

#             try:

#                 result = ask(question)

#                 response = result.get(
#                     "answer",
#                     "No response generated.",
#                 )

#                 context = result.get(
#                     "context",
#                     [],
#                 )

#                 # Ensure context is a list.
#                 if isinstance(context, str):
#                     context = [context]

#                 # Display answer.
#                 st.markdown("### Response")

#                 st.write(response)

#                 # Display retrieved context.
#                 with st.expander(
#                     "Retrieved Context",
#                     expanded=False,
#                 ):

#                     if context:

#                         for index, chunk in enumerate(
#                             context,
#                             start=1,
#                         ):

#                             st.markdown(
#                                 f"**Context {index}**"
#                             )

#                             st.write(chunk)

#                             st.divider()

#                     else:

#                         st.info(
#                             "No context was retrieved."
#                         )

#                 # Structured output.
#                 structured_output = {
#                     "response": response,
#                     "context": context,
#                 }

#                 with st.expander(
#                     "Structured Output",
#                     expanded=True,
#                 ):

#                     st.json(
#                         structured_output
#                     )

#                 # Save assistant message.
#                 st.session_state.messages.append({
#                     "role": "assistant",
#                     "response": response,
#                     "context": context,
#                 })

#             except Exception as error:

#                 st.error(
#                     f"An error occurred: {error}"
#                 )









# import streamlit as st
# import sys
# import uuid
# from pathlib import Path

# # ---------------------------------------------------------
# # Project configuration
# # ---------------------------------------------------------

# PROJECT_ROOT = Path(__file__).resolve().parent.parent

# if str(PROJECT_ROOT) not in sys.path:
#     sys.path.insert(0, str(PROJECT_ROOT))

# from RAGstructure.agent import ask


# # ---------------------------------------------------------
# # Page configuration
# # ---------------------------------------------------------

# st.set_page_config(
#     page_title="Citation-Aware RAG",
#     page_icon="📚",
#     layout="wide",
# )


# # ---------------------------------------------------------
# # Session state initialization
# # ---------------------------------------------------------

# if "chats" not in st.session_state:
#     st.session_state.chats = {}

# if "active_chat" not in st.session_state:
#     st.session_state.active_chat = None


# # ---------------------------------------------------------
# # Chat management functions
# # ---------------------------------------------------------

# def create_new_chat():

#     chat_id = str(uuid.uuid4())

#     st.session_state.chats[chat_id] = {
#         "title": "New Chat",
#         "messages": []
#     }

#     st.session_state.active_chat = chat_id


# def get_active_chat():

#     chat_id = st.session_state.active_chat

#     if chat_id is None:
#         create_new_chat()
#         chat_id = st.session_state.active_chat

#     return st.session_state.chats[chat_id]


# # Create initial conversation
# if not st.session_state.chats:
#     create_new_chat()


# # ---------------------------------------------------------
# # Sidebar - Chat history
# # ---------------------------------------------------------

# with st.sidebar:

#     st.title("📚 RAG Assistant")

#     st.caption("Your document intelligence assistant")

#     st.divider()

#     if st.button(
#         "＋ New Chat",
#         use_container_width=True,
#         type="primary"
#     ):
#         create_new_chat()
#         st.rerun()

#     st.divider()

#     st.subheader("Chat History")

#     # Display conversations, newest first
#     chat_items = list(st.session_state.chats.items())

#     for chat_id, chat in reversed(chat_items):

#         is_active = (
#             chat_id == st.session_state.active_chat
#         )

#         label = chat["title"]

#         if is_active:
#             label = f"● {label}"

#         if st.button(
#             label,
#             key=f"chat_{chat_id}",
#             use_container_width=True
#         ):
#             st.session_state.active_chat = chat_id
#             st.rerun()

#     st.divider()

#     st.caption(
#         f"Total conversations: {len(st.session_state.chats)}"
#     )


# # ---------------------------------------------------------
# # Main application
# # ---------------------------------------------------------

# active_chat = get_active_chat()

# st.title("📚 Citation-Aware RAG")

# st.caption(
#     "Ask questions about your indexed documents."
# )


# # ---------------------------------------------------------
# # Display current conversation history
# # ---------------------------------------------------------

# for message in active_chat["messages"]:

#     with st.chat_message(message["role"]):

#         if message["role"] == "user":

#             st.write(message["content"])

#         elif message["role"] == "assistant":

#             st.markdown("### Response")

#             st.write(message["response"])

#             # Retrieved context
#             with st.expander(
#                 "Retrieved Context",
#                 expanded=False
#             ):

#                 context = message.get("context", [])

#                 if context:

#                     for index, chunk in enumerate(
#                         context,
#                         start=1
#                     ):

#                         st.markdown(f"**Context {index}**")

#                         st.write(chunk)

#                         st.divider()

#                 else:

#                     st.info("No context was retrieved.")

#             # Structured output
#             with st.expander(
#                 "Structured Output",
#                 expanded=False
#             ):

#                 st.json({
#                     "response": message["response"],
#                     "context": message.get("context", [])
#                 })


# # ---------------------------------------------------------
# # Chat input
# # ---------------------------------------------------------

# question = st.chat_input(
#     "Ask a question about your documents..."
# )


# # ---------------------------------------------------------
# # Process new question
# # ---------------------------------------------------------

# if question:

#     # Save user message
#     active_chat["messages"].append({
#         "role": "user",
#         "content": question
#     })

#     # Generate conversation title from first question
#     if active_chat["title"] == "New Chat":

#         active_chat["title"] = (
#             question[:35] + "..."
#             if len(question) > 35
#             else question
#         )

#     # Display user question
#     with st.chat_message("user"):

#         st.write(question)

#     # Generate assistant response
#     with st.chat_message("assistant"):

#         with st.spinner(
#             "Searching documents and generating answer..."
#         ):

#             try:

#                 result = ask(question)

#                 response = result.get(
#                     "answer",
#                     result.get(
#                         "response",
#                         "No response generated."
#                     )
#                 )

#                 context = result.get(
#                     "context",
#                     []
#                 )

#                 if context is None:
#                     context = []

#                 if isinstance(context, str):
#                     context = [context]

#                 # Display response
#                 st.markdown("### Response")

#                 st.write(response)

#                 # Display retrieved context
#                 with st.expander(
#                     "Retrieved Context",
#                     expanded=False
#                 ):

#                     if context:

#                         for index, chunk in enumerate(
#                             context,
#                             start=1
#                         ):

#                             st.markdown(
#                                 f"**Context {index}**"
#                             )

#                             st.write(chunk)

#                             st.divider()

#                     else:

#                         st.info(
#                             "No context was retrieved."
#                         )

#                 # Structured output
#                 structured_output = {
#                     "response": response,
#                     "context": context
#                 }

#                 with st.expander(
#                     "Structured Output",
#                     expanded=False
#                 ):

#                     st.json(structured_output)

#                 # Save assistant response
#                 active_chat["messages"].append({
#                     "role": "assistant",
#                     "response": response,
#                     "context": context
#                 })

#             except Exception as error:

#                 st.error(
#                     f"An error occurred: {error}"
#                 )




import streamlit as st
import sys
import uuid

from pathlib import Path

# ---------------------------------------------------------
# Project configuration
# ---------------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parent.parent

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from RAGstructure.agent import ask
from RAGstructure.evaluation import evaluate_answer


# ---------------------------------------------------------
# Page configuration
# ---------------------------------------------------------

st.set_page_config(
    page_title="Football RAG Assistant",
    page_icon="📚",
    layout="wide",
)


# ---------------------------------------------------------
# Session state
# ---------------------------------------------------------

if "chats" not in st.session_state:
    st.session_state.chats = {}

if "active_chat" not in st.session_state:
    st.session_state.active_chat = None


# ---------------------------------------------------------
# Chat management
# ---------------------------------------------------------

def create_new_chat():

    chat_id = str(uuid.uuid4())

    st.session_state.chats[chat_id] = {
        "title": "New Chat",
        "messages": [],
    }

    st.session_state.active_chat = chat_id


def get_active_chat():

    chat_id = st.session_state.active_chat

    if chat_id is None:
        create_new_chat()
        chat_id = st.session_state.active_chat

    return st.session_state.chats[chat_id]


if not st.session_state.chats:
    create_new_chat()


# ---------------------------------------------------------
# Sidebar
# ---------------------------------------------------------

with st.sidebar:

    st.title("📚 RAG Assistant")

    st.caption("Citation-Aware Document Intelligence")

    st.divider()

    if st.button(
        "＋ New Chat",
        use_container_width=True,
        type="primary",
    ):

        create_new_chat()
        st.rerun()

    st.divider()

    st.subheader("Chat History")

    for chat_id, chat in reversed(
        list(st.session_state.chats.items())
    ):

        label = chat["title"]

        if chat_id == st.session_state.active_chat:
            label = "● " + label

        if st.button(
            label,
            key=f"chat_{chat_id}",
            use_container_width=True,
        ):

            st.session_state.active_chat = chat_id
            st.rerun()

    st.divider()

    st.caption(
        f"Total conversations: "
        f"{len(st.session_state.chats)}"
    )


# ---------------------------------------------------------
# Main application
# ---------------------------------------------------------

active_chat = get_active_chat()

st.title("📚 Citation-Aware RAG")

st.caption(
    "Ask questions about your indexed documents."
)


# ---------------------------------------------------------
# Display evaluation results
# ---------------------------------------------------------

def display_evaluation(evaluation):

    st.markdown("#### Evaluation Results")

    metrics = evaluation["metrics"]

    # Summary scores
    metric_names = [
        name
        for name, result in metrics.items()
        if result["score"] is not None
    ]

    if metric_names:

        columns = st.columns(
            min(len(metric_names), 4)
        )

        for index, metric_name in enumerate(
            metric_names
        ):

            result = metrics[metric_name]

            with columns[index % len(columns)]:

                score = result["score"]

                st.metric(
                    label=metric_name,
                    value=f"{score:.2f}",
                    delta=(
                        "PASS"
                        if result["success"]
                        else "FAIL"
                    ),
                )

    st.divider()

    # Detailed evaluation
    for metric_name, result in metrics.items():

        score = result["score"]

        if score is None:

            status = "NOT RUN / ERROR"

        elif result["success"]:

            status = "PASS"

        else:

            status = "FAIL"

        with st.expander(
            f"{metric_name} — {status}"
        ):

            if score is not None:

                st.progress(
                    max(0.0, min(1.0, score))
                )

                st.write(
                    f"**Score:** {score:.3f}"
                )

            if result["reason"]:

                st.write(
                    f"**Reason:** {result['reason']}"
                )

    st.caption(
        f"Evaluation threshold: "
        f"{evaluation['threshold']}"
    )


# ---------------------------------------------------------
# Display previous messages
# ---------------------------------------------------------

for index, message in enumerate(
    active_chat["messages"]
):

    with st.chat_message(message["role"]):

        if message["role"] == "user":

            st.write(message["content"])

        elif message["role"] == "assistant":

            st.markdown("### Response")

            st.write(message["response"])

            # Retrieved context
            with st.expander(
                "Retrieved Context",
                expanded=False,
            ):

                context = message.get(
                    "context",
                    []
                )

                if context:

                    for chunk_index, chunk in enumerate(
                        context,
                        start=1,
                    ):

                        st.markdown(
                            f"**Context {chunk_index}**"
                        )

                        st.write(chunk)

                        st.divider()

                else:

                    st.info(
                        "No context was retrieved."
                    )

            # Structured output
            with st.expander(
                "Structured Output",
                expanded=False,
            ):

                st.json({
                    "response": message["response"],
                    "context": message.get("context", []),
                })

            # -------------------------------------------------
            # Evaluation section
            # -------------------------------------------------

            st.divider()

            st.markdown("#### Answer Evaluation")

            if message.get("evaluation") is not None:

                display_evaluation(
                    message["evaluation"]
                )

                if st.button(
                    "Re-evaluate Answer",
                    key=f"reevaluate_{index}",
                ):

                    message["evaluation"] = None
                    st.rerun()

            else:

                with st.expander(
                    "Optional: Expected Answer",
                    expanded=False,
                ):

                    expected_answer = st.text_area(
                        "Enter a reference answer "
                        "to enable correctness evaluation.",
                        key=f"expected_{index}",
                        height=100,
                    )

                if st.button(
                    "🔍 Evaluate Answer",
                    key=f"evaluate_{index}",
                    type="primary",
                ):

                    with st.spinner(
                        "Running DeepEval metrics..."
                    ):

                        evaluation = evaluate_answer(
                            question=message["question"],
                            answer=message["response"],
                            context=message.get(
                                "context",
                                []
                            ),
                            expected_answer=(
                                expected_answer.strip()
                                or None
                            ),
                        )

                        message["evaluation"] = evaluation

                    st.rerun()


# ---------------------------------------------------------
# Chat input
# ---------------------------------------------------------

question = st.chat_input(
    "Ask a question about your documents..."
)


# ---------------------------------------------------------
# Generate response
# ---------------------------------------------------------

if question:

    # Save user message
    active_chat["messages"].append({
        "role": "user",
        "content": question,
    })

    # Generate conversation title
    if active_chat["title"] == "New Chat":

        active_chat["title"] = (
            question[:35] + "..."
            if len(question) > 35
            else question
        )

    with st.chat_message("user"):

        st.write(question)

    with st.chat_message("assistant"):

        with st.spinner(
            "Searching documents and generating answer..."
        ):

            try:

                result = ask(question)

                response = result.get(
                    "answer",
                    "No response generated.",
                )

                context = result.get(
                    "context",
                    [],
                )

                if context is None:
                    context = []

                if isinstance(context, str):
                    context = [context]

                # Display response
                st.markdown("### Response")

                st.write(response)

                # Display context
                with st.expander(
                    "Retrieved Context",
                    expanded=False,
                ):

                    if context:

                        for chunk_index, chunk in enumerate(
                            context,
                            start=1,
                        ):

                            st.markdown(
                                f"**Context {chunk_index}**"
                            )

                            st.write(chunk)

                            st.divider()

                    else:

                        st.info(
                            "No context was retrieved."
                        )

                # Save assistant message
                active_chat["messages"].append({
                    "role": "assistant",
                    "question": question,
                    "response": response,
                    "context": context,
                    "evaluation": None,
                })

                st.info(
                    "Your answer is ready. "
                    "Use Evaluate Answer to assess its quality."
                )

            except Exception as error:

                st.error(
                    f"An error occurred: {error}"
                )
