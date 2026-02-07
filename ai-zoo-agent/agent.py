"""
Enhanced ZooAgent with improved prompting, error handling, and animal detection.
"""

import logging
from typing import Dict, Any, Optional, List
import re


class ZooAgent:
    """
    Intelligent zoo guide AI agent that answers animal-related questions
    using Wikipedia as a knowledge source.
    """
    
    def __init__(self, wikipedia_tool):
        """
        Initialize the ZooAgent.
        
        Args:
            wikipedia_tool: Wikipedia search and retrieval tool
        """
        self.wikipedia_tool = wikipedia_tool
        self.logger = logging.getLogger(__name__)
        
        # Common animal-related keywords
        self.animal_keywords = {
            'habitat', 'diet', 'eat', 'live', 'behavior', 'lifespan', 
            'predator', 'prey', 'endangered', 'conservation', 'species',
            'mammal', 'bird', 'reptile', 'amphibian', 'fish', 'insect',
            'wild', 'domestic', 'carnivore', 'herbivore', 'omnivore',
            'nocturnal', 'diurnal', 'migrate', 'hibernate', 'breed',
            'gestation', 'offspring', 'pack', 'herd', 'flock', 'hunt'
        }
        
        # Common non-animal contexts to avoid
        self.non_animal_contexts = {
            'movie', 'film', 'book', 'novel', 'team', 'sports', 
            'restaurant', 'brand', 'company', 'character', 'game',
            'video game', 'song', 'album', 'band'
        }
        
        # Inappropriate content indicators (safety filter)
        self.inappropriate_terms = {
            'zoophilia', 'bestiality', 'paraphilia', 'sexual', 'sexuality',
            'fetish', 'erotic', 'pornography', 'explicit'
        }
        
    def extract_animal_name(self, question: str) -> str:
        """
        Extract the core animal name from a question.
        
        Args:
            question: User's question
            
        Returns:
            Extracted animal name
        """
        # Remove common question words and patterns
        cleaned = question.lower()
        
        # Remove question prefixes
        prefixes = [
            'what does', 'what do', 'where does', 'where do', 
            'how does', 'how do', 'when does', 'when do',
            'why does', 'why do', 'tell me about', 'information about',
            'facts about', 'what is', 'what are', 'who is'
        ]
        
        for prefix in prefixes:
            if cleaned.startswith(prefix):
                cleaned = cleaned[len(prefix):].strip()
                break
        
        # Remove common suffixes
        suffixes = ['habitat', 'diet', 'behavior', 'lifespan', 'live', 'eat']
        for suffix in suffixes:
            if cleaned.endswith(suffix):
                cleaned = cleaned[:-len(suffix)].strip()
        
        # Remove articles and possessives
        cleaned = re.sub(r'\b(a|an|the|their|its)\b', '', cleaned)
        
        # Remove pluralization markers if question words remain
        cleaned = re.sub(r'\s+(do|does)\s+', ' ', cleaned)
        
        # Clean up extra spaces
        cleaned = ' '.join(cleaned.split())
        
        self.logger.debug(f"Extracted animal name: '{cleaned}' from '{question}'")
        return cleaned if cleaned else question
    
    def is_animal_question(self, question: str) -> bool:
        """
        Determine if the question is about animals.
        
        Args:
            question: User's question
            
        Returns:
            True if question appears to be about animals
        """
        question_lower = question.lower()
        
        # Check for non-animal contexts
        for context in self.non_animal_contexts:
            if context in question_lower:
                self.logger.info(f"Non-animal context detected: {context}")
                return False
        
        # Check for animal keywords
        has_animal_keyword = any(keyword in question_lower for keyword in self.animal_keywords)
        
        # If has animal keywords, likely an animal question
        if has_animal_keyword:
            return True
        
        # Otherwise, assume it might be asking about an animal by name
        # (e.g., "tiger", "elephant", "dolphin")
        return True
    
    def _is_content_safe(self, content: str) -> bool:
        """
        Check if content is safe and appropriate for a zoo guide.
        
        Args:
            content: Text content to check
            
        Returns:
            True if content is safe, False if inappropriate
        """
        if not content:
            return False
        
        content_lower = content.lower()
        
        # Check for inappropriate terms
        for term in self.inappropriate_terms:
            if term in content_lower:
                self.logger.warning(f"Inappropriate content detected: contains '{term}'")
                return False
        
        return True
    
    def refine_search_query(self, animal_name: str, question: str) -> List[str]:
        """
        Create refined search queries to prioritize biological/zoological content.
        
        Args:
            animal_name: Extracted animal name
            question: Original question
            
        Returns:
            List of search queries to try
        """
        queries = []
        question_lower = question.lower()
        
        # Primary queries - add specific biological context to avoid ambiguity
        # Don't use just "animal" as it's too generic
        if len(animal_name.split()) == 1 and len(animal_name) > 2:
            # Single word animal name - add "species" for specificity
            queries.append(f"{animal_name} species")
            queries.append(f"{animal_name} wildlife")
        
        # If specific aspect is asked, include it
        if 'habitat' in question_lower or 'live' in question_lower:
            queries.append(f"{animal_name} habitat")
        elif 'diet' in question_lower or 'eat' in question_lower:
            queries.append(f"{animal_name} diet")
        elif 'behavior' in question_lower or 'behav' in question_lower:
            queries.append(f"{animal_name} behavior")
        elif 'conservation' in question_lower or 'endangered' in question_lower:
            queries.append(f"{animal_name} conservation status")
        
        # Add the animal name with "mammal", "bird", etc. if we can infer the type
        # This is a simple heuristic - you could expand this
        common_mammals = {'tiger', 'lion', 'elephant', 'bear', 'wolf', 'fox', 'deer', 'whale', 'dolphin', 'seal'}
        common_birds = {'eagle', 'owl', 'penguin', 'parrot', 'hawk', 'falcon', 'crow', 'sparrow'}
        common_reptiles = {'snake', 'lizard', 'crocodile', 'alligator', 'turtle', 'gecko', 'iguana'}
        
        animal_lower = animal_name.lower()
        if animal_lower in common_mammals:
            queries.append(f"{animal_name} mammal")
        elif animal_lower in common_birds:
            queries.append(f"{animal_name} bird")
        elif animal_lower in common_reptiles:
            queries.append(f"{animal_name} reptile")
        
        # Fallback to just the animal name
        queries.append(animal_name)
        
        return queries
    
    def format_answer(self, wiki_content: str, question: str) -> str:
        """
        Format the Wikipedia content into a friendly, focused answer.
        
        Args:
            wiki_content: Raw Wikipedia content
            question: Original question
            
        Returns:
            Formatted answer
        """
        question_lower = question.lower()
        
        # Try to extract relevant section based on question
        if not wiki_content:
            return "I couldn't find reliable information about that. Could you rephrase your question or ask about a different animal?"
        
        # For now, return a formatted version of the content
        # In a production system, you'd want to use NLP to extract specific sections
        
        # Limit length if too long
        max_length = 1000
        if len(wiki_content) > max_length:
            wiki_content = wiki_content[:max_length] + "..."
        
        return wiki_content
    
    def answer(self, question: str) -> str:
        """
        Answer an animal-related question.
        
        Args:
            question: User's question
            
        Returns:
            Answer string
        """
        try:
            self.logger.info(f"Processing question: {question}")
            
            # Validate input
            if not question or not question.strip():
                return "Please ask me a question about animals!"
            
            # Check if it's an animal question
            if not self.is_animal_question(question):
                return "I'm ZooAI, specialized in answering questions about animals. Could you ask me something about wildlife, animals, or zoology?"
            
            # Extract animal name
            animal_name = self.extract_animal_name(question)
            if not animal_name:
                return "I couldn't identify which animal you're asking about. Could you please clarify?"
            
            # Generate search queries
            search_queries = self.refine_search_query(animal_name, question)
            self.logger.debug(f"Search queries: {search_queries}")
            
            # Try each query until we get good results
            wiki_content = None
            successful_query = None
            
            for query in search_queries:
                try:
                    self.logger.debug(f"Trying query: {query}")
                    wiki_content = self.wikipedia_tool.search(query)
                    
                    if wiki_content and len(wiki_content) > 100:  # Minimum content threshold
                        successful_query = query
                        self.logger.info(f"Successful query: {query}")
                        break
                except Exception as e:
                    self.logger.warning(f"Query '{query}' failed: {e}")
                    continue
            
            if not wiki_content:
                return f"I couldn't find reliable information about '{animal_name}'. This might be a rare species, or perhaps you meant a different animal? Feel free to rephrase your question!"
            
            # SAFETY CHECK: Verify content is appropriate
            if not self._is_content_safe(wiki_content):
                self.logger.warning(f"Content safety check failed for query: {question}")
                return f"I found some information about '{animal_name}', but it doesn't seem to be appropriate for a zoo guide. Could you try asking about a specific wild animal or their habitat, diet, or behavior?"
            
            # Format and return answer
            answer = self.format_answer(wiki_content, question)
            
            self.logger.info("Answer generated successfully")
            return answer
            
        except Exception as e:
            self.logger.error(f"Error processing question: {e}", exc_info=True)
            return "I encountered an error while searching for that information. Please try rephrasing your question or ask about a different animal."
    
    def get_conversation_suggestions(self) -> List[str]:
        """
        Get suggested questions for the user.
        
        Returns:
            List of suggestion strings
        """
        return [
            "Where do tigers live?",
            "What does an elephant eat?",
            "Tell me about dolphins",
            "How long do lions live?",
            "Are pandas endangered?",
            "What is the habitat of polar bears?"
        ]