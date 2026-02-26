"""RAG tools for semantic search on customer documents and notes."""
import os
from typing import List, Optional
import chromadb
from sentence_transformers import SentenceTransformer

from .base import BaseTool, ToolDefinition, ToolResult, ToolStatus
from database import SessionLocal, Customer, Note
from config import settings


class RAGTools(BaseTool):
    """Tools for RAG-based semantic search on customer documents and notes."""
    
    def __init__(self):
        """Initialize RAG tools with ChromaDB and embedding model."""
        self._embedding_model = None
        self._chroma_client = None
        self._collection = None
    
    def _ensure_initialized(self):
        """Lazy initialization of heavy resources."""
        if self._embedding_model is None:
            self._embedding_model = SentenceTransformer('all-MiniLM-L6-v2')
        
        if self._chroma_client is None:
            # Ensure directory exists
            os.makedirs(settings.CHROMA_PERSIST_DIR, exist_ok=True)
            
            # Use PersistentClient for chromadb 0.5+
            self._chroma_client = chromadb.PersistentClient(
                path=settings.CHROMA_PERSIST_DIR
            )
            
            self._collection = self._chroma_client.get_or_create_collection(
                name="customer_notes",
                metadata={"description": "Customer notes and documents for semantic search"}
            )
    
    @property
    def name(self) -> str:
        return "rag_search"
    
    @property
    def description(self) -> str:
        return "Tools for semantic search across customer notes and documents using RAG (Retrieval Augmented Generation)."
    
    def get_tools(self) -> List[ToolDefinition]:
        """Define all RAG-related tools."""
        return [
            ToolDefinition(
                name="semantic_search_notes",
                description="Search for relevant customer notes using natural language. Returns the most semantically similar notes to the query.",
                parameters={
                    "query": {"type": "string", "description": "Natural language search query"},
                    "customer_id": {"type": "integer", "description": "Optional: Filter by specific customer ID"},
                    "limit": {"type": "integer", "description": "Maximum number of results (default: 5)"}
                },
                required_params=["query"]
            ),
            ToolDefinition(
                name="index_customer_notes",
                description="Index or re-index all notes for a specific customer or all customers for semantic search.",
                parameters={
                    "customer_id": {"type": "integer", "description": "Optional: Customer ID to index notes for. If not provided, indexes all customers."}
                },
                required_params=[]
            ),
            ToolDefinition(
                name="find_similar_customers",
                description="Find customers with similar notes or characteristics based on semantic similarity.",
                parameters={
                    "query": {"type": "string", "description": "Description of the type of customer or characteristics to find"},
                    "limit": {"type": "integer", "description": "Maximum number of similar customers to return (default: 5)"}
                },
                required_params=["query"]
            ),
            ToolDefinition(
                name="search_across_all_content",
                description="Search across all customer-related content (notes, interactions descriptions) for relevant information.",
                parameters={
                    "query": {"type": "string", "description": "Natural language search query"},
                    "limit": {"type": "integer", "description": "Maximum number of results (default: 10)"}
                },
                required_params=["query"]
            )
        ]
    
    async def execute(self, function_name: str, **kwargs) -> ToolResult:
        """Execute a RAG tool function."""
        try:
            self._ensure_initialized()
            
            if function_name == "semantic_search_notes":
                return await self._semantic_search_notes(**kwargs)
            elif function_name == "index_customer_notes":
                return await self._index_customer_notes(**kwargs)
            elif function_name == "find_similar_customers":
                return await self._find_similar_customers(**kwargs)
            elif function_name == "search_across_all_content":
                return await self._search_across_all_content(**kwargs)
            else:
                return ToolResult(status=ToolStatus.ERROR, message=f"Unknown function: {function_name}")
        except Exception as e:
            return ToolResult(status=ToolStatus.ERROR, message=str(e))
    
    def _embed_text(self, text: str) -> List[float]:
        """Generate embedding for text."""
        return self._embedding_model.encode(text).tolist()
    
    async def _semantic_search_notes(self, query: str, customer_id: int = None, limit: int = 5) -> ToolResult:
        """Search for relevant notes using semantic similarity."""
        try:
            query_embedding = self._embed_text(query)
            
            where_filter = None
            if customer_id:
                where_filter = {"customer_id": str(customer_id)}
            
            results = self._collection.query(
                query_embeddings=[query_embedding],
                n_results=limit,
                where=where_filter
            )
            
            if not results or not results['documents'] or not results['documents'][0]:
                return ToolResult(
                    status=ToolStatus.SUCCESS,
                    data={"results": []},
                    message="No relevant notes found. You may need to index customer notes first using index_customer_notes."
                )
            
            formatted_results = []
            for i, doc in enumerate(results['documents'][0]):
                metadata = results['metadatas'][0][i] if results['metadatas'] else {}
                formatted_results.append({
                    "content": doc,
                    "note_id": metadata.get("note_id"),
                    "customer_id": metadata.get("customer_id"),
                    "customer_name": metadata.get("customer_name"),
                    "title": metadata.get("title"),
                    "relevance_score": 1 - results['distances'][0][i] if results['distances'] else None
                })
            
            return ToolResult(status=ToolStatus.SUCCESS, data={"results": formatted_results})
        except Exception as e:
            return ToolResult(status=ToolStatus.ERROR, message=f"Semantic search failed: {str(e)}")
    
    async def _index_customer_notes(self, customer_id: int = None) -> ToolResult:
        """Index customer notes for semantic search."""
        db = SessionLocal()
        try:
            query = db.query(Note, Customer).join(Customer, Note.customer_id == Customer.id)
            
            if customer_id:
                query = query.filter(Note.customer_id == customer_id)
            
            notes_with_customers = query.all()
            
            if not notes_with_customers:
                return ToolResult(
                    status=ToolStatus.SUCCESS,
                    data={"indexed_count": 0},
                    message="No notes found to index"
                )
            
            # Prepare documents for indexing
            ids = []
            documents = []
            metadatas = []
            embeddings = []
            
            for note, customer in notes_with_customers:
                doc_id = f"note_{note.id}"
                
                # Delete existing entry if present
                try:
                    self._collection.delete(ids=[doc_id])
                except:
                    pass
                
                doc_text = f"{note.title}\n\n{note.content}"
                
                ids.append(doc_id)
                documents.append(doc_text)
                metadatas.append({
                    "note_id": str(note.id),
                    "customer_id": str(customer.id),
                    "customer_name": customer.name,
                    "title": note.title,
                    "type": "note"
                })
                embeddings.append(self._embed_text(doc_text))
            
            # Add to collection
            self._collection.add(
                ids=ids,
                documents=documents,
                metadatas=metadatas,
                embeddings=embeddings
            )
            
            return ToolResult(
                status=ToolStatus.SUCCESS,
                data={"indexed_count": len(ids)},
                message=f"Successfully indexed {len(ids)} notes"
            )
        except Exception as e:
            return ToolResult(status=ToolStatus.ERROR, message=f"Indexing failed: {str(e)}")
        finally:
            db.close()
    
    async def _find_similar_customers(self, query: str, limit: int = 5) -> ToolResult:
        """Find customers with similar notes based on query."""
        search_result = await self._semantic_search_notes(query=query, limit=limit * 2)
        
        if not search_result.success:
            return search_result
        
        # Group by customer and deduplicate
        customer_scores = {}
        for result in search_result.data.get("results", []):
            cust_id = result.get("customer_id")
            if cust_id and cust_id not in customer_scores:
                customer_scores[cust_id] = {
                    "customer_id": cust_id,
                    "customer_name": result.get("customer_name"),
                    "relevance_score": result.get("relevance_score"),
                    "matching_notes": []
                }
            if cust_id:
                customer_scores[cust_id]["matching_notes"].append({
                    "title": result.get("title"),
                    "snippet": result.get("content", "")[:200] + "..."
                })
        
        # Sort by relevance and limit
        similar_customers = sorted(
            customer_scores.values(),
            key=lambda x: x.get("relevance_score", 0),
            reverse=True
        )[:limit]
        
        return ToolResult(status=ToolStatus.SUCCESS, data={"similar_customers": similar_customers})
    
    async def _search_across_all_content(self, query: str, limit: int = 10) -> ToolResult:
        """Search across all indexed content."""
        return await self._semantic_search_notes(query=query, limit=limit)
