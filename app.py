import streamlit as st
import os
from dotenv import load_dotenv
from book_search import BookSearcher
from ai_assistant import AIBookAssistant

# Load environment variables
load_dotenv()

# Page configuration
st.set_page_config(
    page_title="AI Book Search",
    page_icon="\U0001F4DA",
    layout="wide"
)

# Initialize session state
if "search_results" not in st.session_state:
    st.session_state.search_results = []
if "ai_recommendations" not in st.session_state:
    st.session_state.ai_recommendations = ""


def initialize_services():
    """Initialize book searcher and AI assistant"""
    api_key = os.getenv("GOOGLE_API_KEY")
    if not api_key:
        st.error("GOOGLE_API_KEY not found. Please add it to your .env file.")
        st.stop()

    book_searcher = BookSearcher()
    ai_assistant = AIBookAssistant(api_key)
    return book_searcher, ai_assistant


def display_book(book: dict, searcher: BookSearcher):
    """Display a single book in a nice format"""
    col1, col2 = st.columns([1, 3])

    with col1:
        cover_url = searcher.get_cover_url(book.get("cover_id"))
        if cover_url:
            st.image(cover_url, width=150)
        else:
            st.write("No cover available")

    with col2:
        st.subheader(book["title"])
        authors = ", ".join(book.get("authors", ["Unknown"]))
        st.write(f"**Author(s):** {authors}")
        st.write(f"**Published:** {book['year']}")

        if book.get("subjects"):
            subjects = ", ".join(book["subjects"][:3])
            st.write(f"**Subjects:** {subjects}")

        if book.get("isbn") != "N/A":
            st.write(f"**ISBN:** {book['isbn']}")


def main():
    book_searcher, ai_assistant = initialize_services()

    # Header
    st.title("\U0001F4DA AI Book Search Tool")
    st.markdown("Search for books using natural language and get AI-powered recommendations")

    # Sidebar for search options
    with st.sidebar:
        st.header("Search Options")
        search_type = st.selectbox(
            "Search by:",
            ["General Search", "Author", "Subject/Genre"]
        )

        num_results = st.slider("Number of results", 5, 50, 20)

        st.markdown("---")
        st.markdown("### About")
        st.markdown("This tool uses:")
        st.markdown("- Google Gemini AI for intelligent recommendations")
        st.markdown("- Open Library API for book data")

    # Main search interface
    search_query = st.text_input(
        "What are you looking for?",
        placeholder="e.g., 'science fiction about space', 'books by Agatha Christie', 'mystery novels'"
    )

    col1, col2 = st.columns([1, 4])
    with col1:
        search_button = st.button("Search Books", type="primary", use_container_width=True)
    with col2:
        enhance_query = st.checkbox("Use AI to enhance my query", value=False)

    if search_button and search_query:
        with st.spinner("Searching for books..."):
            # Optionally enhance query with AI
            enhanced_query = search_query
            if enhance_query:
                with st.spinner("Enhancing search query with AI..."):
                    enhanced_query = ai_assistant.enhance_search_query(search_query)
                    if enhanced_query != search_query:
                        st.info(f"Enhanced query: {enhanced_query}")

            # Search based on type
            if search_type == "Author":
                results = book_searcher.search_by_author(enhanced_query, limit=num_results)
            elif search_type == "Subject/Genre":
                results = book_searcher.search_by_subject(enhanced_query, limit=num_results)
            else:
                results = book_searcher.search_books(enhanced_query, limit=num_results)

            st.session_state.search_results = results

            # Get AI recommendations
            if results:
                with st.spinner("Getting AI recommendations..."):
                    st.session_state.ai_recommendations = ai_assistant.get_book_recommendations(
                        results, search_query
                    )

    # Display results
    if st.session_state.search_results:
        st.markdown("---")
        st.header(f"Found {len(st.session_state.search_results)} books")

        # Display AI recommendations first
        if st.session_state.ai_recommendations:
            with st.expander("\U0001F916 AI Recommendations & Insights", expanded=True):
                st.markdown(st.session_state.ai_recommendations)

        st.markdown("---")
        st.subheader("Search Results")

        # Display books
        for i, book in enumerate(st.session_state.search_results):
            with st.container():
                display_book(book, book_searcher)
                if i < len(st.session_state.search_results) - 1:
                    st.markdown("---")

    elif search_button:
        st.warning("No books found. Try a different search query.")

    # AI Q&A section
    st.markdown("---")
    st.subheader("\U0001F4AC Ask the AI Book Assistant")
    question = st.text_input(
        "Have a question about books?",
        placeholder="e.g., 'What's the difference between science fiction and fantasy?'"
    )

    if st.button("Ask") and question:
        with st.spinner("Thinking..."):
            answer = ai_assistant.answer_book_question(
                question,
                context_books=st.session_state.search_results if st.session_state.search_results else None
            )
            st.info(answer)


if __name__ == "__main__":
    main()
