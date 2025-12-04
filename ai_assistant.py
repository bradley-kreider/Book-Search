import os
import google.generativeai as genai
from typing import List, Dict


class AIBookAssistant:
    """AI-powered book assistant using Google Gemini API"""

    def __init__(self, api_key: str):
        genai.configure(api_key=api_key)
        self.model = genai.GenerativeModel('gemini-flash-latest')

    def enhance_search_query(self, user_query: str) -> str:
        """
        Use AI to enhance and understand user's search intent

        Args:
            user_query: Original user search query

        Returns:
            Enhanced search query optimized for book search
        """
        try:
            prompt = f"""You are a librarian helping someone search for books.
Given this search query: "{user_query}"

Extract the key search terms that would work best for a book database search.
Consider: book titles, authors, genres, topics, themes.
Return ONLY the optimized search terms, nothing else."""

            response = self.model.generate_content(prompt)
            return response.text.strip()
        except Exception as e:
            print(f"Error enhancing query: {e}")
            return user_query

    def get_book_recommendations(self, books: List[Dict], user_query: str) -> str:
        """
        Get AI-powered recommendations based on search results

        Args:
            books: List of book dictionaries from search results
            user_query: Original user query

        Returns:
            AI-generated recommendations and insights
        """
        if not books:
            return "No books found to analyze."

        try:
            books_summary = []
            for i, book in enumerate(books[:10], 1):
                authors = ", ".join(book.get("authors", ["Unknown"]))
                subjects = ", ".join(book.get("subjects", [])[:3])
                books_summary.append(
                    f"{i}. {book['title']} by {authors} ({book['year']}) - Subjects: {subjects}"
                )

            books_text = "\n".join(books_summary)

            prompt = f"""You are a knowledgeable book advisor. A user searched for: "{user_query}"

Here are the top search results:
{books_text}

Provide:
1. A brief analysis of these results (2-3 sentences)
2. Top 3 specific book recommendations from the list with reasons why
3. One suggestion for related topics or genres they might enjoy

Keep it concise and helpful."""

            response = self.model.generate_content(prompt)
            return response.text.strip()
        except Exception as e:
            print(f"Error getting recommendations: {e}")
            return "Unable to generate recommendations at this time."

    def answer_book_question(self, question: str, context_books: List[Dict] = None) -> str:
        """
        Answer general questions about books using AI

        Args:
            question: User's question
            context_books: Optional list of books for context

        Returns:
            AI-generated answer
        """
        try:
            context = ""
            if context_books:
                books_list = [
                    f"- {book['title']} by {', '.join(book.get('authors', ['Unknown']))}"
                    for book in context_books[:5]
                ]
                context = f"\n\nContext - Recent search results:\n" + "\n".join(books_list)

            prompt = f"""You are a helpful book assistant. Answer this question: {question}{context}

Provide a clear, concise answer."""

            response = self.model.generate_content(prompt)
            return response.text.strip()
        except Exception as e:
            print(f"Error answering question: {e}")
            return "Unable to answer the question at this time."
