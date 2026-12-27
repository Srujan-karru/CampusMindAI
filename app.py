import requests
import streamlit as st
import search
import time

# Page configuration
st.set_page_config(
    page_title="AISHE AI Assistant",
    page_icon="📚",
    layout="centered"
)

# Application heading
st.title("📚 AISHE AI Assistant")
st.caption(
    "Ask questions about the All India Survey on "
    "Higher Education 2023–24."
)


# Display retrieved sources
def display_sources(sources):
    with st.expander("View sources"):
        for source in sources:
            st.markdown(source)
            st.divider()


# Initialize chat history
if "messages" not in st.session_state:
    st.session_state.messages = []


# Display previous conversations
for message in st.session_state.messages:

    with st.chat_message(message["role"]):
        st.markdown(message["content"])

        if "sources" in message:
            display_sources(message["sources"])

        if "response_time" in message:
            st.caption(
                f"Response time: {message['response_time']:.2f} seconds"
            )


# Accept user questions
question = st.chat_input(
    "Ask something about the AISHE report..."
)


if question:

    # Display user question
    st.session_state.messages.append({
        "role": "user",
        "content": question
    })

    with st.chat_message("user"):
        st.markdown(question)


    # Generate AI answer
    with st.chat_message("assistant"):

        try:
            with st.spinner(
                "Searching the report and generating an answer..."
            ):

                start_time = time.time()

                context, results = search.search_documents(question)

                answer = search.generate_answer(
                    question,
                    context
                )

                response_time = time.time() - start_time


            # Display answer
            st.markdown(answer)


            # Prepare source passages
            sources = []

            for score, index in results:

                page = search.chunks[index]["page"]

                passage = search.chunks[index]["text"].strip()

                sources.append(
                    f"**Page {page}** | "
                    f"Similarity: {score:.4f}\n\n"
                    f"{passage[:700]}"
                )


            # Display source passages
            display_sources(sources)


            # Display response time
            st.caption(
                f"Response time: {response_time:.2f} seconds"
            )


            # Save assistant response
            st.session_state.messages.append({
                "role": "assistant",
                "content": answer,
                "sources": sources,
                "response_time": response_time
            })


        except requests.exceptions.RequestException as error:
            st.error(
                "Could not connect to the local AI model. "
                "Please check whether Ollama is running."
            )

        except Exception as error:
            st.error(f"An unexpected error occurred: {error}")
