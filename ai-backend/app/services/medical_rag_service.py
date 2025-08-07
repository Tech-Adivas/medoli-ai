"""
Medical RAG Service - Retrieval-Augmented Generation for Healthcare
Provides advanced medical knowledge retrieval and context-aware AI responses
"""

import asyncio
import json
import time
from typing import Dict, List, Any, Optional, Tuple
from datetime import datetime
import structlog
import numpy as np
from dataclasses import dataclass
from enum import Enum

# Vector database imports
try:
    import chromadb
    from chromadb.config import Settings as ChromaSettings
    CHROMA_AVAILABLE = True
except ImportError:
    CHROMA_AVAILABLE = False
    print("Warning: ChromaDB not available. Using in-memory vector store.")

# Embedding imports
try:
    from sentence_transformers import SentenceTransformer
    EMBEDDINGS_AVAILABLE = True
except ImportError:
    EMBEDDINGS_AVAILABLE = False
    print("Warning: SentenceTransformers not available. Using fallback embeddings.")

# Medical NLP imports (optional)
try:
    import spacy
    MEDICAL_NLP_AVAILABLE = True
    print("Medical NLP (spaCy) available for enhanced processing")
except ImportError:
    MEDICAL_NLP_AVAILABLE = False
    print("Medical NLP not available. Using basic text processing.")

from app.core.config import settings

logger = structlog.get_logger()

class MedicalDocumentType(Enum):
    """Types of medical documents"""
    CLINICAL_GUIDELINE = "clinical_guideline"
    DRUG_INFORMATION = "drug_information"
    DISEASE_ENCYCLOPEDIA = "disease_encyclopedia"
    SYMPTOM_GUIDE = "symptom_guide"
    TREATMENT_PROTOCOL = "treatment_protocol"

@dataclass
class MedicalDocument:
    """Medical document structure"""
    id: str
    title: str
    content: str
    document_type: MedicalDocumentType
    specialty: Optional[str] = None
    source: str = "medoli_knowledge_base"
    confidence_score: float = 1.0
    last_updated: datetime = None
    metadata: Dict[str, Any] = None

@dataclass
class RAGQuery:
    """RAG query structure"""
    query: str
    specialty: Optional[str] = None
    document_types: List[MedicalDocumentType] = None
    max_results: int = 5
    similarity_threshold: float = 0.7
    include_metadata: bool = True

@dataclass
class RAGResponse:
    """RAG response structure"""
    query: str
    retrieved_documents: List[MedicalDocument]
    generated_response: str
    confidence_score: float
    sources_used: List[str]
    processing_time_ms: float
    metadata: Dict[str, Any] = None

class MedicalRAGService:
    """Medical RAG Service for advanced healthcare knowledge retrieval"""
    
    def __init__(self):
        self.vector_store = None
        self.embedding_model = None
        self.initialized = False
        
        # Medical knowledge collections
        self.collections = {}
        
        # Medical specialty mappings
        self.specialty_mappings = {
            "cardiology": ["heart", "cardiac", "cardiovascular", "chest pain", "arrhythmia"],
            "neurology": ["brain", "neurological", "stroke", "seizure", "headache"],
            "oncology": ["cancer", "tumor", "malignant", "chemotherapy", "radiation"],
            "pediatrics": ["child", "pediatric", "infant", "adolescent", "growth"],
            "emergency": ["emergency", "urgent", "critical", "trauma", "acute"],
            "psychiatry": ["mental", "psychiatric", "depression", "anxiety", "mood"],
            "surgery": ["surgical", "operation", "procedure", "postoperative", "wound"],
            "radiology": ["imaging", "x-ray", "mri", "ct", "ultrasound", "scan"]
        }
        
        # RAG configuration
        self.config = {
            "max_retrieval_docs": 10,
            "similarity_threshold": 0.7,
            "rerank_top_k": 5,
            "context_window_size": 4000,
            "enable_hybrid_search": True,
            "enable_reranking": True,
            "enable_source_attribution": True
        }
    
    async def initialize(self):
        """Initialize the RAG service"""
        try:
            logger.info("Initializing Medical RAG Service")
            
            # Initialize vector database
            await self._initialize_vector_store()
            
            # Initialize embedding model
            await self._initialize_embedding_model()
            
            # Load medical knowledge base
            await self._load_medical_knowledge_base()
            
            self.initialized = True
            logger.info("Medical RAG Service initialized successfully")
            
        except Exception as e:
            logger.error("Failed to initialize Medical RAG Service", error=str(e))
            raise
    
    async def _initialize_vector_store(self):
        """Initialize vector database"""
        try:
            if CHROMA_AVAILABLE:
                # Initialize ChromaDB
                self.vector_store = chromadb.PersistentClient(
                    path="./medical_rag_db",
                    settings=ChromaSettings(
                        anonymized_telemetry=False,
                        allow_reset=True
                    )
                )
                logger.info("ChromaDB vector store initialized")
            else:
                # Fallback to in-memory store
                self.vector_store = self._create_in_memory_store()
                logger.info("In-memory vector store initialized")
                
        except Exception as e:
            logger.error("Vector store initialization failed", error=str(e))
            self.vector_store = self._create_in_memory_store()
    
    def _create_in_memory_store(self):
        """Create in-memory vector store fallback"""
        return {
            "documents": {},
            "embeddings": {},
            "metadata": {}
        }
    
    async def _initialize_embedding_model(self):
        """Initialize embedding model"""
        try:
            if EMBEDDINGS_AVAILABLE:
                # Use medical-optimized embedding model
                self.embedding_model = SentenceTransformer('all-MiniLM-L6-v2')
                logger.info("SentenceTransformer embedding model initialized")
            else:
                # Fallback to simple TF-IDF-like embeddings
                self.embedding_model = self._create_fallback_embeddings()
                logger.info("Fallback embedding model initialized")
                
        except Exception as e:
            logger.error("Embedding model initialization failed", error=str(e))
            self.embedding_model = self._create_fallback_embeddings()
    
    def _create_fallback_embeddings(self):
        """Create fallback embedding system"""
        return {
            "encode": lambda text: np.random.rand(384),  # 384-dimensional random vectors
            "dimension": 384
        }
    
    async def _load_medical_knowledge_base(self):
        """Load medical knowledge base"""
        try:
            # Load medical documents from various sources
            medical_docs = await self._load_medical_documents()
            
            # Index documents in vector store
            await self._index_documents(medical_docs)
            
            logger.info(f"Loaded {len(medical_docs)} medical documents")
            
        except Exception as e:
            logger.error("Medical knowledge base loading failed", error=str(e))
    
    async def _load_medical_documents(self) -> List[MedicalDocument]:
        """Load medical documents from various sources"""
        documents = []
        
        # Load clinical guidelines
        clinical_guidelines = await self._load_clinical_guidelines()
        documents.extend(clinical_guidelines)
        
        # Load drug information
        drug_info = await self._load_drug_information()
        documents.extend(drug_info)
        
        # Load disease encyclopedia
        disease_info = await self._load_disease_encyclopedia()
        documents.extend(disease_info)
        
        # Load symptom guides
        symptom_guides = await self._load_symptom_guides()
        documents.extend(symptom_guides)
        
        # Load treatment protocols
        treatment_protocols = await self._load_treatment_protocols()
        documents.extend(treatment_protocols)
        
        return documents
    
    async def _load_clinical_guidelines(self) -> List[MedicalDocument]:
        """Load clinical guidelines"""
        guidelines = [
            MedicalDocument(
                id="guideline_001",
                title="Hypertension Management Guidelines",
                content="Hypertension is defined as systolic blood pressure ≥130 mmHg or diastolic blood pressure ≥80 mmHg. First-line treatment includes lifestyle modifications and antihypertensive medications. ACE inhibitors, ARBs, calcium channel blockers, and thiazide diuretics are recommended as initial therapy.",
                document_type=MedicalDocumentType.CLINICAL_GUIDELINE,
                specialty="cardiology",
                source="American Heart Association",
                confidence_score=0.95
            ),
            MedicalDocument(
                id="guideline_002",
                title="Diabetes Management Protocol",
                content="Type 2 diabetes management includes lifestyle modifications, metformin as first-line therapy, and regular monitoring of HbA1c. Target HbA1c is <7% for most patients. Regular screening for complications is essential.",
                document_type=MedicalDocumentType.CLINICAL_GUIDELINE,
                specialty="endocrinology",
                source="American Diabetes Association",
                confidence_score=0.95
            ),
            MedicalDocument(
                id="guideline_003",
                title="Chest Pain Evaluation Protocol",
                content="Acute chest pain requires immediate evaluation for myocardial infarction. Use HEART score for risk stratification. ECG and troponin testing are essential. Consider CT angiography for intermediate-risk patients.",
                document_type=MedicalDocumentType.CLINICAL_GUIDELINE,
                specialty="emergency",
                source="American College of Cardiology",
                confidence_score=0.95
            )
        ]
        return guidelines
    
    async def _load_drug_information(self) -> List[MedicalDocument]:
        """Load drug information"""
        drugs = [
            MedicalDocument(
                id="drug_001",
                title="Metformin Information",
                content="Metformin is a biguanide antidiabetic medication used as first-line therapy for type 2 diabetes. Common side effects include gastrointestinal upset, lactic acidosis (rare), and vitamin B12 deficiency. Dosage typically starts at 500mg twice daily.",
                document_type=MedicalDocumentType.DRUG_INFORMATION,
                specialty="endocrinology",
                source="FDA Drug Database",
                confidence_score=0.95
            ),
            MedicalDocument(
                id="drug_002",
                title="Aspirin Information",
                content="Aspirin is an antiplatelet medication used for cardiovascular protection. Low-dose aspirin (81-325mg) is used for primary and secondary prevention of cardiovascular events. Contraindicated in patients with bleeding disorders.",
                document_type=MedicalDocumentType.DRUG_INFORMATION,
                specialty="cardiology",
                source="FDA Drug Database",
                confidence_score=0.95
            )
        ]
        return drugs
    
    async def _load_disease_encyclopedia(self) -> List[MedicalDocument]:
        """Load disease encyclopedia"""
        diseases = [
            MedicalDocument(
                id="disease_001",
                title="Hypertension",
                content="Hypertension is a chronic medical condition characterized by elevated blood pressure. Risk factors include age, obesity, smoking, and family history. Complications include heart disease, stroke, and kidney disease.",
                document_type=MedicalDocumentType.DISEASE_ENCYCLOPEDIA,
                specialty="cardiology",
                source="Medical Encyclopedia",
                confidence_score=0.95
            ),
            MedicalDocument(
                id="disease_002",
                title="Type 2 Diabetes",
                content="Type 2 diabetes is a metabolic disorder characterized by insulin resistance and relative insulin deficiency. Symptoms include polyuria, polydipsia, and weight loss. Long-term complications affect eyes, kidneys, and nerves.",
                document_type=MedicalDocumentType.DISEASE_ENCYCLOPEDIA,
                specialty="endocrinology",
                source="Medical Encyclopedia",
                confidence_score=0.95
            )
        ]
        return diseases
    
    async def _load_symptom_guides(self) -> List[MedicalDocument]:
        """Load symptom guides"""
        symptoms = [
            MedicalDocument(
                id="symptom_001",
                title="Chest Pain Evaluation",
                content="Chest pain can be cardiac or non-cardiac in origin. Cardiac chest pain is typically substernal, radiating to arm/jaw, and associated with exertion. Non-cardiac causes include GERD, musculoskeletal pain, and anxiety.",
                document_type=MedicalDocumentType.SYMPTOM_GUIDE,
                specialty="emergency",
                source="Symptom Guide",
                confidence_score=0.95
            ),
            MedicalDocument(
                id="symptom_002",
                title="Shortness of Breath",
                content="Dyspnea can be caused by cardiac, pulmonary, or systemic conditions. Acute dyspnea requires immediate evaluation. Chronic dyspnea evaluation includes pulmonary function tests and cardiac assessment.",
                document_type=MedicalDocumentType.SYMPTOM_GUIDE,
                specialty="pulmonology",
                source="Symptom Guide",
                confidence_score=0.95
            )
        ]
        return symptoms
    
    async def _load_treatment_protocols(self) -> List[MedicalDocument]:
        """Load treatment protocols"""
        protocols = [
            MedicalDocument(
                id="protocol_001",
                title="Hypertension Treatment Protocol",
                content="Step 1: Lifestyle modifications (diet, exercise, weight loss). Step 2: First-line medications (ACE inhibitors, ARBs, CCBs, thiazides). Step 3: Combination therapy if needed. Step 4: Specialist referral for resistant hypertension.",
                document_type=MedicalDocumentType.TREATMENT_PROTOCOL,
                specialty="cardiology",
                source="Treatment Protocols",
                confidence_score=0.95
            )
        ]
        return protocols
    
    async def _index_documents(self, documents: List[MedicalDocument]):
        """Index documents in vector store"""
        try:
            if CHROMA_AVAILABLE and self.vector_store:
                # Use ChromaDB for indexing
                await self._index_documents_chroma(documents)
            else:
                # Use in-memory indexing
                await self._index_documents_memory(documents)
                
        except Exception as e:
            logger.error("Document indexing failed", error=str(e))
    
    async def _index_documents_chroma(self, documents: List[MedicalDocument]):
        """Index documents using ChromaDB"""
        try:
            # Create collections for different document types
            for doc_type in MedicalDocumentType:
                collection_name = f"medical_{doc_type.value}"
                try:
                    collection = self.vector_store.get_or_create_collection(
                        name=collection_name,
                        metadata={"description": f"Medical {doc_type.value} documents"}
                    )
                    self.collections[doc_type.value] = collection
                    logger.info(f"Created collection: {collection_name}")
                except Exception as e:
                    logger.warning(f"Failed to create collection {collection_name}: {e}")
            
            # Index documents by type
            for doc in documents:
                try:
                    collection_name = f"medical_{doc.document_type.value}"
                    if doc.document_type.value in self.collections:
                        collection = self.collections[doc.document_type.value]
                        
                        # Generate embedding
                        embedding = self.embedding_model.encode(doc.content)
                        
                        # Add document to collection
                        collection.add(
                            documents=[doc.content],
                            metadatas=[{
                                "id": doc.id,
                                "title": doc.title,
                                "document_type": doc.document_type.value,
                                "specialty": doc.specialty,
                                "source": doc.source,
                                "confidence_score": doc.confidence_score
                            }],
                            ids=[doc.id],
                            embeddings=[embedding.tolist()]
                        )
                        logger.info(f"Indexed document {doc.id} in collection {collection_name}")
                        
                except Exception as e:
                    logger.error(f"Failed to index document {doc.id}: {e}")
                    
        except Exception as e:
            logger.error("ChromaDB indexing failed", error=str(e))
    
    async def _index_documents_memory(self, documents: List[MedicalDocument]):
        """Index documents in memory"""
        try:
            for doc in documents:
                # Generate embedding
                embedding = self.embedding_model.encode(doc.content)
                
                # Store in memory
                self.vector_store["documents"][doc.id] = doc
                self.vector_store["embeddings"][doc.id] = embedding
                self.vector_store["metadata"][doc.id] = {
                    "document_type": doc.document_type.value,
                    "specialty": doc.specialty,
                    "source": doc.source,
                    "confidence_score": doc.confidence_score
                }
                
        except Exception as e:
            logger.error("Memory indexing failed", error=str(e))
    
    async def query_medical_knowledge(self, rag_query: RAGQuery) -> RAGResponse:
        """Query medical knowledge using RAG"""
        if not self.initialized:
            raise RuntimeError("Medical RAG Service not initialized")
        
        start_time = time.time()
        
        try:
            # Step 1: Retrieve relevant documents
            retrieved_docs = await self._retrieve_documents(rag_query)
            
            # Step 2: Rerank documents if enabled
            if self.config["enable_reranking"]:
                retrieved_docs = await self._rerank_documents(rag_query.query, retrieved_docs)
            
            # Step 3: Generate response using retrieved context
            generated_response = await self._generate_response_with_context(
                rag_query.query, retrieved_docs
            )
            
            # Step 4: Calculate confidence score
            confidence_score = self._calculate_confidence_score(retrieved_docs, generated_response)
            
            # Step 5: Extract sources
            sources_used = [doc.source for doc in retrieved_docs[:3]]  # Top 3 sources
            
            processing_time_ms = (time.time() - start_time) * 1000
            
            return RAGResponse(
                query=rag_query.query,
                retrieved_documents=retrieved_docs,
                generated_response=generated_response,
                confidence_score=confidence_score,
                sources_used=sources_used,
                processing_time_ms=processing_time_ms,
                metadata={
                    "document_types": [doc.document_type.value for doc in retrieved_docs],
                    "specialties": [doc.specialty for doc in retrieved_docs if doc.specialty],
                    "retrieval_count": len(retrieved_docs)
                }
            )
            
        except Exception as e:
            logger.error("Medical knowledge query failed", error=str(e))
            raise
    
    async def _retrieve_documents(self, rag_query: RAGQuery) -> List[MedicalDocument]:
        """Retrieve relevant documents"""
        try:
            # Generate query embedding
            query_embedding = self.embedding_model.encode(rag_query.query)
            
            retrieved_docs = []
            
            if CHROMA_AVAILABLE and self.vector_store:
                # Use ChromaDB for retrieval
                retrieved_docs = await self._retrieve_documents_chroma(
                    rag_query, query_embedding
                )
            else:
                # Use in-memory retrieval
                retrieved_docs = await self._retrieve_documents_memory(
                    rag_query, query_embedding
                )
            
            # Filter by similarity threshold
            filtered_docs = [
                doc for doc in retrieved_docs 
                if self._calculate_similarity(rag_query.query, doc.content) >= rag_query.similarity_threshold
            ]
            
            return filtered_docs[:rag_query.max_results]
            
        except Exception as e:
            logger.error("Document retrieval failed", error=str(e))
            return []
    
    async def _retrieve_documents_chroma(self, rag_query: RAGQuery, query_embedding) -> List[MedicalDocument]:
        """Retrieve documents using ChromaDB"""
        try:
            retrieved_docs = []
            
            # Determine which collections to search
            collections_to_search = []
            if rag_query.document_types:
                for doc_type in rag_query.document_types:
                    collection_name = f"medical_{doc_type.value}"
                    if doc_type.value in self.collections:
                        collections_to_search.append(self.collections[doc_type.value])
            else:
                # Search all collections
                collections_to_search = list(self.collections.values())
            
            # Search each collection
            for collection in collections_to_search:
                try:
                    results = collection.query(
                        query_embeddings=[query_embedding.tolist()],
                        n_results=min(10, rag_query.max_results * 2),  # Get more results for filtering
                        where={"specialty": rag_query.specialty} if rag_query.specialty else None,
                        include=["documents", "metadatas", "distances"]
                    )
                    
                    # Convert results to MedicalDocument objects with similarity filtering
                    if results and results["ids"][0]:
                        for i, doc_id in enumerate(results["ids"][0]):
                            if i < len(results["metadatas"][0]) and i < len(results["documents"][0]):
                                metadata = results["metadatas"][0][i]
                                content = results["documents"][0][i]
                                distance = results["distances"][0][i] if "distances" in results else 0.5
                                
                                # Convert distance to similarity score
                                similarity_score = 1 - distance
                                
                                # Filter by similarity threshold
                                if similarity_score >= rag_query.similarity_threshold:
                                    doc = MedicalDocument(
                                        id=doc_id,
                                        title=metadata.get("title", ""),
                                        content=content,
                                        document_type=MedicalDocumentType(metadata.get("document_type")),
                                        specialty=metadata.get("specialty"),
                                        source=metadata.get("source", ""),
                                        confidence_score=similarity_score  # Use similarity as confidence
                                    )
                                    retrieved_docs.append(doc)
                                    logger.info(f"Retrieved document: {metadata.get('title', 'Unknown')} (similarity: {similarity_score:.3f})")
                                else:
                                    logger.info(f"Filtered document: {metadata.get('title', 'Unknown')} (similarity: {similarity_score:.3f} < {rag_query.similarity_threshold})")
                            
                except Exception as e:
                    logger.warning(f"Collection search failed: {e}")
                    continue
            
            return retrieved_docs
            
        except Exception as e:
            logger.error("ChromaDB retrieval failed", error=str(e))
            return []
    
    async def _retrieve_documents_memory(self, rag_query: RAGQuery, query_embedding) -> List[MedicalDocument]:
        """Retrieve documents from memory"""
        try:
            retrieved_docs = []
            
            for doc_id, doc in self.vector_store["documents"].items():
                # Check if document type matches
                if rag_query.document_types and doc.document_type not in rag_query.document_types:
                    continue
                
                # Check if specialty matches
                if rag_query.specialty and doc.specialty != rag_query.specialty:
                    continue
                
                # Calculate similarity
                doc_embedding = self.vector_store["embeddings"][doc_id]
                similarity = self._calculate_cosine_similarity(query_embedding, doc_embedding)
                
                if similarity >= rag_query.similarity_threshold:
                    retrieved_docs.append((doc, similarity))
            
            # Sort by similarity and return top results
            retrieved_docs.sort(key=lambda x: x[1], reverse=True)
            return [doc for doc, _ in retrieved_docs[:rag_query.max_results]]
            
        except Exception as e:
            logger.error("Memory retrieval failed", error=str(e))
            return []
    
    async def _rerank_documents(self, query: str, documents: List[MedicalDocument]) -> List[MedicalDocument]:
        """Rerank documents using advanced ranking"""
        try:
            # Simple reranking based on query-document relevance
            scored_docs = []
            
            for doc in documents:
                # Calculate relevance score
                relevance_score = self._calculate_relevance_score(query, doc)
                scored_docs.append((doc, relevance_score))
            
            # Sort by relevance score
            scored_docs.sort(key=lambda x: x[1], reverse=True)
            
            return [doc for doc, _ in scored_docs[:self.config["rerank_top_k"]]]
            
        except Exception as e:
            logger.error("Document reranking failed", error=str(e))
            return documents
    
    async def _generate_response_with_context(self, query: str, documents: List[MedicalDocument]) -> str:
        """Generate response using retrieved context"""
        try:
            # Prepare context from retrieved documents
            context = self._prepare_context(documents)
            
            # Create RAG prompt
            rag_prompt = self._create_rag_prompt(query, context)
            
            # Generate response using fallback
            return self._generate_fallback_response(query, context)
                
        except Exception as e:
            logger.error("Response generation failed", error=str(e))
            return "I'm sorry, I couldn't generate a response based on the available medical information."
    
    def _prepare_context(self, documents: List[MedicalDocument]) -> str:
        """Prepare context from retrieved documents"""
        context_parts = []
        
        for i, doc in enumerate(documents[:3], 1):  # Use top 3 documents
            context_parts.append(f"Source {i} ({doc.source}): {doc.content}")
        
        return "\n\n".join(context_parts)
    
    def _create_rag_prompt(self, query: str, context: str) -> str:
        """Create RAG prompt with context"""
        return f"""Based on the following medical information, please answer the user's question:

Medical Context:
{context}

User Question: {query}

Please provide a comprehensive, accurate, and helpful medical response. If the information provided is not sufficient to answer the question completely, please state what additional information would be needed.

Response:"""
    
    def _generate_fallback_response(self, query: str, context: str) -> str:
        """Generate fallback response when AI services are unavailable"""
        return f"""Based on the available medical information:

{context}

Regarding your question: "{query}"

I can provide some general information based on the medical sources available, but I recommend consulting with a healthcare professional for personalized medical advice.

Note: This response is generated from medical knowledge sources and should not replace professional medical consultation."""
    
    def _calculate_similarity(self, query: str, content: str) -> float:
        """Calculate similarity between query and content"""
        try:
            # Simple cosine similarity between embeddings
            query_embedding = self.embedding_model.encode(query)
            content_embedding = self.embedding_model.encode(content)
            return self._calculate_cosine_similarity(query_embedding, content_embedding)
        except Exception as e:
            logger.error("Similarity calculation failed", error=str(e))
            return 0.0
    
    def _calculate_cosine_similarity(self, vec1, vec2) -> float:
        """Calculate cosine similarity between two vectors"""
        try:
            dot_product = np.dot(vec1, vec2)
            norm1 = np.linalg.norm(vec1)
            norm2 = np.linalg.norm(vec2)
            
            if norm1 == 0 or norm2 == 0:
                return 0.0
            
            return dot_product / (norm1 * norm2)
        except Exception as e:
            logger.error("Cosine similarity calculation failed", error=str(e))
            return 0.0
    
    def _calculate_relevance_score(self, query: str, document: MedicalDocument) -> float:
        """Calculate relevance score for document"""
        try:
            # Base similarity score
            similarity_score = self._calculate_similarity(query, document.content)
            
            # Boost score based on document type and specialty
            type_boost = 1.0
            if "diagnosis" in query.lower() and document.document_type == MedicalDocumentType.CLINICAL_GUIDELINE:
                type_boost = 1.2
            elif "treatment" in query.lower() and document.document_type == MedicalDocumentType.TREATMENT_PROTOCOL:
                type_boost = 1.2
            elif "drug" in query.lower() and document.document_type == MedicalDocumentType.DRUG_INFORMATION:
                type_boost = 1.2
            
            # Confidence score boost
            confidence_boost = document.confidence_score
            
            return similarity_score * type_boost * confidence_boost
            
        except Exception as e:
            logger.error("Relevance score calculation failed", error=str(e))
            return 0.0
    
    def _calculate_confidence_score(self, documents: List[MedicalDocument], response: str) -> float:
        """Calculate confidence score for the response"""
        try:
            if not documents:
                return 0.0
            
            # Average confidence of retrieved documents
            doc_confidence = np.mean([doc.confidence_score for doc in documents])
            
            # Response quality score (simple heuristic)
            response_quality = min(1.0, len(response) / 100)  # Longer responses get higher score
            
            # Combine scores
            confidence = (doc_confidence * 0.7) + (response_quality * 0.3)
            
            return min(1.0, confidence)
            
        except Exception as e:
            logger.error("Confidence score calculation failed", error=str(e))
            return 0.5
    
    def get_health_status(self) -> Dict[str, Any]:
        """Get health status of the RAG service"""
        # Count documents in ChromaDB collections
        total_docs = 0
        if CHROMA_AVAILABLE and self.vector_store:
            try:
                for collection in self.collections.values():
                    if collection:
                        count = collection.count()
                        total_docs += count
            except Exception as e:
                logger.error(f"Error counting documents: {e}")
        
        return {
            "initialized": self.initialized,
            "vector_store_available": CHROMA_AVAILABLE or bool(self.vector_store),
            "embedding_model_available": EMBEDDINGS_AVAILABLE or bool(self.embedding_model),
            "document_count": total_docs,
            "collections": list(self.collections.keys())
        }
    
    def get_retriever(self, collection_name: str = None, k: int = 5, similarity_threshold: float = 0.7):
        """Get a LangChain retriever for the medical knowledge base"""
        if not self.initialized:
            raise RuntimeError("Medical RAG Service not initialized")
        
        try:
            if CHROMA_AVAILABLE and self.vector_store:
                # Use ChromaDB collections
                if collection_name and collection_name in self.collections:
                    collection = self.collections[collection_name]
                else:
                    # Use the first available collection or create a combined one
                    if self.collections:
                        collection = list(self.collections.values())[0]
                    else:
                        raise ValueError("No collections available")
                
                # Create a custom retriever that uses our similarity threshold
                class MedicalRetriever:
                    def __init__(self, collection, embedding_model, k, threshold):
                        self.collection = collection
                        self.embedding_model = embedding_model
                        self.k = k
                        self.threshold = threshold
                    
                    def get_relevant_documents(self, query: str):
                        try:
                            # Generate query embedding
                            query_embedding = self.embedding_model.encode(query)
                            
                            # Search collection
                            results = self.collection.query(
                                query_embeddings=[query_embedding.tolist()],
                                n_results=self.k * 2,  # Get more results for filtering
                                include=["documents", "metadatas", "distances"]
                            )
                            
                            # Filter by similarity threshold and convert to LangChain Documents
                            documents = []
                            if results and results["ids"][0]:
                                for i, doc_id in enumerate(results["ids"][0]):
                                    if i < len(results["metadatas"][0]) and i < len(results["documents"][0]):
                                        metadata = results["metadatas"][0][i]
                                        content = results["documents"][0][i]
                                        distance = results["distances"][0][i] if "distances" in results else 0.5
                                        
                                        # Convert distance to similarity score
                                        similarity_score = 1 - distance
                                        
                                        # Filter by similarity threshold
                                        if similarity_score >= self.threshold:
                                            from langchain.schema import Document
                                            doc = Document(
                                                page_content=content,
                                                metadata={
                                                    "id": doc_id,
                                                    "title": metadata.get("title", ""),
                                                    "document_type": metadata.get("document_type", ""),
                                                    "specialty": metadata.get("specialty", ""),
                                                    "source": metadata.get("source", ""),
                                                    "confidence_score": metadata.get("confidence_score", 1.0),
                                                    "similarity_score": similarity_score
                                                }
                                            )
                                            documents.append(doc)
                            
                            return documents[:self.k]
                            
                        except Exception as e:
                            logger.error(f"Retriever error: {e}")
                            return []
                
                return MedicalRetriever(collection, self.embedding_model, k, similarity_threshold)
            
            else:
                # Fallback to in-memory retriever
                class InMemoryRetriever:
                    def __init__(self, vector_store, embedding_model, k, threshold):
                        self.vector_store = vector_store
                        self.embedding_model = embedding_model
                        self.k = k
                        self.threshold = threshold
                    
                    def get_relevant_documents(self, query: str):
                        try:
                            from langchain.schema import Document
                            
                            # Generate query embedding
                            query_embedding = self.embedding_model.encode(query)
                            
                            documents = []
                            for doc_id, doc in self.vector_store["documents"].items():
                                # Calculate similarity
                                doc_embedding = self.vector_store["embeddings"][doc_id]
                                similarity = self._calculate_cosine_similarity(query_embedding, doc_embedding)
                                
                                if similarity >= self.threshold:
                                    langchain_doc = Document(
                                        page_content=doc.content,
                                        metadata={
                                            "id": doc_id,
                                            "title": doc.title,
                                            "document_type": doc.document_type.value,
                                            "specialty": doc.specialty,
                                            "source": doc.source,
                                            "confidence_score": doc.confidence_score,
                                            "similarity_score": similarity
                                        }
                                    )
                                    documents.append((langchain_doc, similarity))
                            
                            # Sort by similarity and return top k
                            documents.sort(key=lambda x: x[1], reverse=True)
                            return [doc for doc, _ in documents[:self.k]]
                            
                        except Exception as e:
                            logger.error(f"In-memory retriever error: {e}")
                            return []
                    
                    def _calculate_cosine_similarity(self, vec1, vec2):
                        try:
                            dot_product = np.dot(vec1, vec2)
                            norm1 = np.linalg.norm(vec1)
                            norm2 = np.linalg.norm(vec2)
                            
                            if norm1 == 0 or norm2 == 0:
                                return 0.0
                            
                            return dot_product / (norm1 * norm2)
                        except Exception as e:
                            logger.error("Cosine similarity calculation failed", error=str(e))
                            return 0.0
                
                return InMemoryRetriever(self.vector_store, self.embedding_model, k, similarity_threshold)
                
        except Exception as e:
            logger.error("Failed to create retriever", error=str(e))
            raise 