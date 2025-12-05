import os
import google.generativeai as genai
import requests
from typing import List, Dict, Optional


class AIBookAssistant:
    """AI-powered book assistant using Google Gemini API"""

    def __init__(self, api_key: str):
        genai.configure(api_key=api_key)
        self.model = genai.GenerativeModel('gemini-flash-latest')
        self.openlibrary_base = "https://openlibrary.org"

    def _fetch_book_cover(self, title: str, author: str) -> Optional[str]:
        """
        Fetch book cover image URL from Open Library or Google Books API

        Args:
            title: Book title
            author: Book author

        Returns:
            Cover URL if found, None otherwise
        """
        # Try Open Library first
        try:
            search_url = f"{self.openlibrary_base}/search.json"
            params = {
                "title": title,
                "author": author,
                "limit": 1,
                "fields": "cover_i"
            }

            response = requests.get(search_url, params=params, timeout=5)
            response.raise_for_status()
            data = response.json()

            if data.get("docs") and len(data["docs"]) > 0:
                cover_id = data["docs"][0].get("cover_i")
                if cover_id:
                    return f"https://covers.openlibrary.org/b/id/{cover_id}-M.jpg"
        except Exception as e:
            print(f"Open Library error for {title}: {e}")

        # Try Google Books API as fallback
        try:
            google_books_url = "https://www.googleapis.com/books/v1/volumes"
            params = {
                "q": f"intitle:{title}+inauthor:{author}",
                "maxResults": 1
            }

            response = requests.get(google_books_url, params=params, timeout=5)
            response.raise_for_status()
            data = response.json()

            if data.get("items") and len(data["items"]) > 0:
                volume_info = data["items"][0].get("volumeInfo", {})
                image_links = volume_info.get("imageLinks", {})
                # Try to get the highest quality image available
                cover_url = (image_links.get("large") or
                           image_links.get("medium") or
                           image_links.get("thumbnail"))
                if cover_url:
                    return cover_url
        except Exception as e:
            print(f"Google Books error for {title}: {e}")

        return None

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

    def get_book_recommendations(self, books: List[Dict], user_query: str) -> List[Dict]:
        """
        Get AI-powered book recommendations based on user query

        Args:
            books: List of book dictionaries from search results (for context)
            user_query: Original user query

        Returns:
            List of AI-recommended books in the same format as BookSearcher results
        """
        try:
            # Build context from existing search results
            context_text = ""
            if books:
                books_summary = [f"- {book['title']} by {', '.join(book.get('authors', ['Unknown']))}"
                                for book in books[:5]]
                context_text = "\n\nCurrent search results include:\n" + "\n".join(books_summary)

            prompt = f"""You are a knowledgeable librarian. A user is searching for: "{user_query}"
{context_text}

Based on this query, suggest 3-5 excellent book recommendations. For each book provide:
- Title (exact title)
- Author name(s)
- Publication year (approximate if unsure)
- Brief description or reason for recommendation (1-2 sentences)

Format your response EXACTLY as follows for each book:
TITLE: [book title]
AUTHOR: [author name]
YEAR: [year]
DESCRIPTION: [why you recommend this book]
---

Provide books that match the user's interest, including both popular and hidden gem recommendations."""

            response = self.model.generate_content(prompt)
            text = response.text.strip()

            # Parse AI response into structured book format
            ai_books = []
            book_entries = text.split("---")

            for entry in book_entries:
                if not entry.strip():
                    continue

                title = None
                authors = []
                year = "N/A"
                description = ""

                for line in entry.strip().split("\n"):
                    line = line.strip()
                    if line.startswith("TITLE:"):
                        title = line.replace("TITLE:", "").strip()
                    elif line.startswith("AUTHOR:"):
                        author_text = line.replace("AUTHOR:", "").strip()
                        authors = [a.strip() for a in author_text.split(",")]
                    elif line.startswith("YEAR:"):
                        year_text = line.replace("YEAR:", "").strip()
                        try:
                            year = int(year_text)
                        except:
                            year = year_text
                    elif line.startswith("DESCRIPTION:"):
                        description = line.replace("DESCRIPTION:", "").strip()

                if title and authors:
                    # Fetch cover image URL for this book
                    cover_url = self._fetch_book_cover(title, authors[0])

                    ai_books.append({
                        "title": title,
                        "authors": authors,
                        "year": year,
                        "isbn": "N/A",
                        "subjects": ["AI Recommendation"],
                        "cover_id": None,
                        "cover_url": cover_url,  # Direct URL for AI recommendations
                        "key": "",
                        "ai_recommended": True,
                        "ai_description": description
                    })

            return ai_books

        except Exception as e:
            print(f"Error getting recommendations: {e}")
            return []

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
