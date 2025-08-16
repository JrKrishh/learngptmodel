"""
RAG System for CBSE Syllabus-Aligned Content Retrieval
Lightweight vector database with semantic search capabilities
"""

import chromadb
from sentence_transformers import SentenceTransformer
from typing import Dict, List, Tuple, Optional
import json
import os
from config import config

class RAGSystem:
    def __init__(self):
        self.embedding_model = None
        self.vector_db = None
        self.collection = None
        
        # Ensure data directory exists
        os.makedirs(config.VECTOR_DB_PATH, exist_ok=True)
        
        self._initialize_models()
        self._setup_database()
    
    def _initialize_models(self):
        """Initialize embedding model for semantic search"""
        try:
            # Use bge-small-en for better retrieval performance
            model_name = config.EMBEDDING_MODEL  # "BAAI/bge-small-en-v1.5"
            self.embedding_model = SentenceTransformer(model_name)
            print(f"Loaded embedding model: {model_name}")
        except Exception as e:
            print(f"Warning: Could not load embedding model: {e}")
            self.embedding_model = None
    
    def _setup_database(self):
        """Setup ChromaDB vector database"""
        try:
            self.vector_db = chromadb.PersistentClient(path=config.VECTOR_DB_PATH)
            
            # Create or get collection
            try:
                self.collection = self.vector_db.get_collection("cbse_content")
            except:
                self.collection = self.vector_db.create_collection("cbse_content")
            
            print("Vector database initialized successfully")
            
        except Exception as e:
            print(f"Warning: Could not setup vector database: {e}")
            self.vector_db = None
            self.collection = None
    
    def add_content(self, content_items: List[Dict]):
        """
        Add CBSE content to the vector database
        
        Args:
            content_items: List of dicts with keys:
                - text: content text
                - subject: subject name
                - chapter: chapter name
                - skill: skill identifier
                - title: content title
                - location: page/section reference
        """
        if not self.collection or not self.embedding_model:
            print("RAG system not properly initialized")
            return
        
        try:
            texts = []
            metadatas = []
            ids = []
            
            for i, item in enumerate(content_items):
                texts.append(item["text"])
                metadatas.append({
                    "subject": item.get("subject", ""),
                    "chapter": item.get("chapter", ""),
                    "skill": item.get("skill", ""),
                    "title": item.get("title", ""),
                    "location": item.get("location", "")
                })
                ids.append(f"content_{i}")
            
            # Generate embeddings
            embeddings = self.embedding_model.encode(texts).tolist()
            
            # Add to collection
            self.collection.add(
                embeddings=embeddings,
                documents=texts,
                metadatas=metadatas,
                ids=ids
            )
            
            print(f"Added {len(content_items)} content items to vector database")
            
        except Exception as e:
            print(f"Error adding content: {e}")
    
    def retrieve(self, query: str, subject: str = None, chapter: str = None, 
                top_k: int = None) -> List[Dict]:
        """
        Retrieve relevant content for a query
        
        Args:
            query: Search query
            subject: Filter by subject (optional)
            chapter: Filter by chapter (optional)
            top_k: Number of results to return
            
        Returns:
            List of dicts with retrieved content and metadata
        """
        if not self.collection or not self.embedding_model:
            return self._fallback_retrieval(query, subject, chapter)
        
        try:
            top_k = top_k or config.TOP_K_RETRIEVAL
            
            # Generate query embedding
            query_embedding = self.embedding_model.encode([query]).tolist()
            
            # Build where clause for filtering
            where_clause = {}
            if subject:
                where_clause["subject"] = subject
            if chapter:
                where_clause["chapter"] = chapter
            
            # Query the collection
            results = self.collection.query(
                query_embeddings=query_embedding,
                n_results=top_k,
                where=where_clause if where_clause else None
            )
            
            # Format results
            formatted_results = []
            for i in range(len(results["documents"][0])):
                formatted_results.append({
                    "text": results["documents"][0][i],
                    "metadata": results["metadatas"][0][i],
                    "distance": results["distances"][0][i] if "distances" in results else 0.0
                })
            
            return formatted_results
            
        except Exception as e:
            print(f"Error in retrieval: {e}")
            return self._fallback_retrieval(query, subject, chapter)
    
    def _fallback_retrieval(self, query: str, subject: str = None, chapter: str = None) -> List[Dict]:
        """Fallback retrieval using keyword matching"""
        
        # Sample CBSE content for fallback
        fallback_content = {
            "math": {
                "algebra": [
                    {
                        "text": "Quadratic equations are polynomial equations of degree 2. The standard form is ax² + bx + c = 0 where a ≠ 0. The discriminant Δ = b² - 4ac determines the nature of roots.",
                        "title": "Quadratic Equations",
                        "location": "CBSE Class 10, Unit II, Section 3"
                    },
                    {
                        "text": "Linear equations in two variables can be solved using substitution, elimination, or graphical methods. The solution represents the point of intersection of two lines.",
                        "title": "Linear Equations",
                        "location": "CBSE Class 10, Unit II, Section 2"
                    }
                ],
                "geometry": [
                    {
                        "text": "The area of a triangle can be calculated using the formula A = ½ × base × height. For right triangles, the Pythagorean theorem states a² + b² = c².",
                        "title": "Triangle Properties",
                        "location": "CBSE Class 10, Unit III, Section 1"
                    }
                ]
            },
            "physics": {
                "mechanics": [
                    {
                        "text": "Newton's laws of motion describe the relationship between forces and motion. The second law states F = ma, where F is force, m is mass, and a is acceleration.",
                        "title": "Newton's Laws",
                        "location": "CBSE Class 10, Unit I, Section 2"
                    }
                ],
                "optics": [
                    {
                        "text": "Light follows the laws of reflection and refraction. The angle of incidence equals the angle of reflection. Snell's law governs refraction.",
                        "title": "Light Properties",
                        "location": "CBSE Class 10, Unit II, Section 1"
                    }
                ]
            },
            "chemistry": {
                "reactions": [
                    {
                        "text": "Chemical equations must be balanced to satisfy the law of conservation of mass. The number of atoms of each element must be equal on both sides.",
                        "title": "Balancing Equations",
                        "location": "CBSE Class 10, Unit I, Section 3"
                    }
                ]
            },
            "biology": {
                "cells": [
                    {
                        "text": "Cells are the basic structural and functional units of life. They contain organelles like nucleus, mitochondria, and endoplasmic reticulum.",
                        "title": "Cell Structure",
                        "location": "CBSE Class 10, Unit I, Section 1"
                    }
                ]
            }
        }
        
        # Simple keyword matching
        query_lower = query.lower()
        results = []
        
        # Search in relevant subject/chapter
        if subject and subject in fallback_content:
            subject_content = fallback_content[subject]
            
            if chapter and chapter in subject_content:
                # Search in specific chapter
                for item in subject_content[chapter]:
                    if any(word in query_lower for word in item["text"].lower().split()):
                        results.append({
                            "text": item["text"],
                            "metadata": {
                                "subject": subject,
                                "chapter": chapter,
                                "title": item["title"],
                                "location": item["location"]
                            },
                            "distance": 0.1  # Low distance for fallback
                        })
            else:
                # Search in all chapters of subject
                for chapter_name, chapter_content in subject_content.items():
                    for item in chapter_content:
                        if any(word in query_lower for word in item["text"].lower().split()):
                            results.append({
                                "text": item["text"],
                                "metadata": {
                                    "subject": subject,
                                    "chapter": chapter_name,
                                    "title": item["title"],
                                    "location": item["location"]
                                },
                                "distance": 0.2
                            })
        
        # Limit results
        return results[:config.TOP_K_RETRIEVAL]
    
    def get_citations(self, retrieved_content: List[Dict]) -> List[Dict]:
        """Extract citations from retrieved content"""
        citations = []
        
        for item in retrieved_content:
            metadata = item.get("metadata", {})
            citation = {
                "title": metadata.get("title", "CBSE Content"),
                "loc": metadata.get("location", "Unknown location")
            }
            citations.append(citation)
        
        return citations
    
    def search_by_skill(self, skill: str, subject: str = None) -> List[Dict]:
        """Search for content related to a specific skill"""
        if not self.collection:
            return []
        
        try:
            # Query by skill metadata
            where_clause = {"skill": skill}
            if subject:
                where_clause["subject"] = subject
            
            results = self.collection.get(
                where=where_clause,
                limit=10
            )
            
            formatted_results = []
            for i in range(len(results["documents"])):
                formatted_results.append({
                    "text": results["documents"][i],
                    "metadata": results["metadatas"][i],
                    "distance": 0.0
                })
            
            return formatted_results
            
        except Exception as e:
            print(f"Error searching by skill: {e}")
            return []

# Global RAG instance
rag_system = RAGSystem()
