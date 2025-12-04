import requests
from typing import List, Dict, Optional


class BookSearcher:
    """Handles book search using Open Library API"""

    def __init__(self):
        self.base_url = "https://openlibrary.org"

    def search_books(self, query: str, limit: int = 20) -> List[Dict]:
        """
        Search for books using Open Library API

        Args:
            query: Search query (can be title, author, subject, etc.)
            limit: Maximum number of results to return

        Returns:
            List of book dictionaries with relevant information
        """
        try:
            search_url = f"{self.base_url}/search.json"
            params = {
                "q": query,
                "limit": limit,
                "fields": "key,title,author_name,first_publish_year,isbn,publisher,subject,cover_i"
            }

            response = requests.get(search_url, params=params, timeout=10)
            response.raise_for_status()
            data = response.json()

            books = []
            for doc in data.get("docs", []):
                book = {
                    "title": doc.get("title", "Unknown Title"),
                    "authors": doc.get("author_name", ["Unknown Author"]),
                    "year": doc.get("first_publish_year", "N/A"),
                    "isbn": doc.get("isbn", ["N/A"])[0] if doc.get("isbn") else "N/A",
                    "subjects": doc.get("subject", [])[:5],  # Limit to 5 subjects
                    "cover_id": doc.get("cover_i"),
                    "key": doc.get("key", "")
                }
                books.append(book)

            return books
        except requests.exceptions.RequestException as e:
            print(f"Error searching books: {e}")
            return []

    def get_cover_url(self, cover_id: Optional[int], size: str = "M") -> Optional[str]:
        """
        Get book cover image URL

        Args:
            cover_id: Cover ID from Open Library
            size: Size of cover (S, M, L)

        Returns:
            URL to cover image or None if not available
        """
        if cover_id:
            return f"https://covers.openlibrary.org/b/id/{cover_id}-{size}.jpg"
        return None

    def search_by_author(self, author: str, limit: int = 20) -> List[Dict]:
        """Search for books by a specific author"""
        return self.search_books(f"author:{author}", limit=limit)

    def search_by_subject(self, subject: str, limit: int = 20) -> List[Dict]:
        """Search for books by subject/genre"""
        return self.search_books(f"subject:{subject}", limit=limit)
