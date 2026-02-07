"""
Enhanced Wikipedia tool with improved search, error handling, and animal-focused filtering.
"""

import logging
import wikipedia
from typing import Optional, List, Dict, Any
import re


class WikipediaTool:
    """
    Tool for searching and retrieving animal information from Wikipedia.
    """
    
    def __init__(self, language: str = 'en'):
        """
        Initialize the Wikipedia tool.
        
        Args:
            language: Wikipedia language code (default: 'en')
        """
        wikipedia.set_lang(language)
        self.logger = logging.getLogger(__name__)
        
        # Keywords that indicate a biological/animal page
        self.biological_indicators = {
            'species', 'genus', 'family', 'order', 'class', 'phylum',
            'animal', 'mammal', 'bird', 'reptile', 'amphibian', 'fish',
            'conservation status', 'habitat', 'diet', 'predator', 'prey',
            'wildlife', 'zoology', 'fauna'
        }
        
        # Keywords that indicate non-biological pages to avoid
        self.non_biological_indicators = {
            'film', 'movie', 'album', 'song', 'band', 'novel', 'book',
            'character', 'fiction', 'team', 'club', 'company', 'brand',
            'video game', 'game', 'television', 'tv show', 'series'
        }
        
        # Blocked terms for inappropriate content (hard blocks)
        self.blocked_terms = {
            'zoophilia', 'bestiality', 'paraphilia', 'sexual', 'sexuality',
            'fetish', 'erotic', 'pornography'
        }
    
    def _is_biological_page(self, page_title: str, page_summary: str) -> bool:
        """
        Determine if a Wikipedia page is about a biological entity.
        
        Args:
            page_title: Title of the page
            page_summary: Summary/first paragraph of the page
            
        Returns:
            True if the page appears to be about biology/animals
        """
        combined_text = f"{page_title} {page_summary}".lower()
        
        # HARD BLOCK: Check for inappropriate/blocked content first
        for blocked_term in self.blocked_terms:
            if blocked_term in combined_text:
                self.logger.warning(f"Page '{page_title}' BLOCKED: contains inappropriate term '{blocked_term}'")
                return False
        
        # Check for non-biological indicators (disqualifiers)
        non_bio_score = sum(1 for indicator in self.non_biological_indicators 
                           if indicator in combined_text)
        
        if non_bio_score >= 2:  # Strong indication it's not biological
            self.logger.debug(f"Page '{page_title}' rejected: non-biological content")
            return False
        
        # Check for biological indicators
        bio_score = sum(1 for indicator in self.biological_indicators 
                       if indicator in combined_text)
        
        # If we have at least 2 biological indicators, it's likely a good page
        is_biological = bio_score >= 2
        
        self.logger.debug(f"Page '{page_title}': bio_score={bio_score}, non_bio_score={non_bio_score}, is_biological={is_biological}")
        
        return is_biological
    
    def _clean_summary(self, summary: str) -> str:
        """
        Clean and format Wikipedia summary for better readability.
        
        Args:
            summary: Raw Wikipedia summary
            
        Returns:
            Cleaned summary
        """
        # Remove citation markers like [1], [2], etc.
        cleaned = re.sub(r'\[\d+\]', '', summary)
        
        # Remove extra whitespace
        cleaned = ' '.join(cleaned.split())
        
        return cleaned
    
    def search(self, query: str, sentences: int = 5) -> Optional[str]:
        """
        Search Wikipedia for information about an animal.
        
        Args:
            query: Search query (animal name or question)
            sentences: Number of sentences to retrieve from summary
            
        Returns:
            Wikipedia summary or None if not found
        """
        try:
            self.logger.info(f"Searching Wikipedia for: '{query}'")
            
            # Search for pages
            search_results = wikipedia.search(query, results=5)
            
            if not search_results:
                self.logger.warning(f"No search results for '{query}'")
                return None
            
            self.logger.debug(f"Search results: {search_results}")
            
            # Try each result until we find a good biological page
            for result in search_results:
                try:
                    # Get the page
                    page = wikipedia.page(result, auto_suggest=False)
                    
                    # Check if it's a biological page
                    summary_preview = page.summary[:500]  # First 500 chars for checking
                    
                    if self._is_biological_page(page.title, summary_preview):
                        # Get the full summary with requested number of sentences
                        full_summary = wikipedia.summary(result, sentences=sentences, auto_suggest=False)
                        cleaned_summary = self._clean_summary(full_summary)
                        
                        self.logger.info(f"Found biological page: '{page.title}'")
                        return cleaned_summary
                    else:
                        self.logger.debug(f"Skipping non-biological page: '{page.title}'")
                        
                except wikipedia.exceptions.DisambiguationError as e:
                    # Handle disambiguation pages
                    self.logger.debug(f"Disambiguation page encountered: {e.options[:3]}")
                    
                    # Try the first few disambiguation options
                    for option in e.options[:3]:
                        try:
                            page = wikipedia.page(option, auto_suggest=False)
                            summary_preview = page.summary[:500]
                            
                            if self._is_biological_page(page.title, summary_preview):
                                full_summary = wikipedia.summary(option, sentences=sentences, auto_suggest=False)
                                cleaned_summary = self._clean_summary(full_summary)
                                
                                self.logger.info(f"Found biological page from disambiguation: '{page.title}'")
                                return cleaned_summary
                        except Exception as inner_e:
                            self.logger.debug(f"Failed to process disambiguation option '{option}': {inner_e}")
                            continue
                    
                except wikipedia.exceptions.PageError:
                    self.logger.debug(f"Page not found: '{result}'")
                    continue
                    
                except Exception as e:
                    self.logger.warning(f"Error processing page '{result}': {e}")
                    continue
            
            # If we get here, we didn't find any suitable biological pages
            self.logger.warning(f"No suitable biological pages found for '{query}'")
            return None
            
        except wikipedia.exceptions.WikipediaException as e:
            self.logger.error(f"Wikipedia API error: {e}")
            return None
            
        except Exception as e:
            self.logger.error(f"Unexpected error in Wikipedia search: {e}", exc_info=True)
            return None
    
    def get_page_url(self, query: str) -> Optional[str]:
        """
        Get the URL of a Wikipedia page.
        
        Args:
            query: Page title or search query
            
        Returns:
            URL string or None
        """
        try:
            page = wikipedia.page(query, auto_suggest=True)
            return page.url
        except Exception as e:
            self.logger.error(f"Error getting page URL: {e}")
            return None
    
    def get_detailed_info(self, query: str) -> Optional[Dict[str, Any]]:
        """
        Get detailed information about an animal from Wikipedia.
        
        Args:
            query: Animal name or search query
            
        Returns:
            Dictionary with title, summary, url, and other metadata
        """
        try:
            search_results = wikipedia.search(query, results=5)
            
            if not search_results:
                return None
            
            for result in search_results:
                try:
                    page = wikipedia.page(result, auto_suggest=False)
                    summary_preview = page.summary[:500]
                    
                    if self._is_biological_page(page.title, summary_preview):
                        return {
                            'title': page.title,
                            'summary': self._clean_summary(page.summary),
                            'url': page.url,
                            'categories': page.categories[:10],  # First 10 categories
                            'links': page.links[:20]  # First 20 related links
                        }
                        
                except Exception as e:
                    self.logger.debug(f"Error getting detailed info for '{result}': {e}")
                    continue
            
            return None
            
        except Exception as e:
            self.logger.error(f"Error in get_detailed_info: {e}", exc_info=True)
            return None