"""
Customer AI App - FastAPI Backend

A customer management application with AI-powered chat interface.
Uses Gemini LLM to orchestrate MCP-style tools for:
- Customer database operations
- RAG-based semantic search on customer documents
- External service integrations
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import uvicorn

from config import settings
from database import Base, engine
from routers import chat_router, customers_router

# Create database tables
Base.metadata.create_all(bind=engine)

# Initialize FastAPI app
app = FastAPI(
    title="Customer AI App",
    description="Customer management application with AI-powered chat interface",
    version="1.0.0"
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(chat_router)
app.include_router(customers_router)


@app.get("/")
async def root():
    """Root endpoint - API health check."""
    return {
        "message": "Customer AI App API",
        "status": "running",
        "version": "1.0.0"
    }


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy"}


# Seed some sample data on startup
@app.on_event("startup")
async def startup_event():
    """Initialize sample data on startup."""
    from database import SessionLocal, Customer, Note, Interaction
    
    db = SessionLocal()
    try:
        # Check if we already have data
        if db.query(Customer).count() == 0:
            # Create sample customers
            sample_customers = [
                Customer(
                    name="Marie Dupont",
                    email="marie.dupont@example.com",
                    phone="+33 6 12 34 56 78",
                    company="TechCorp France",
                    status="active",
                    total_revenue=15000.0
                ),
                Customer(
                    name="Jean Martin",
                    email="jean.martin@example.com",
                    phone="+33 6 98 76 54 32",
                    company="Digital Solutions",
                    status="active",
                    total_revenue=25000.0
                ),
                Customer(
                    name="Sophie Bernard",
                    email="sophie.bernard@example.com",
                    phone="+33 6 11 22 33 44",
                    company="StartUp Innovation",
                    status="prospect",
                    total_revenue=0.0
                ),
                Customer(
                    name="Pierre Leroy",
                    email="pierre.leroy@example.com",
                    phone="+33 6 55 66 77 88",
                    company="Entreprise Traditionnelle",
                    status="inactive",
                    total_revenue=8000.0
                ),
                Customer(
                    name="Isabelle Moreau",
                    email="isabelle.moreau@example.com",
                    phone="+33 6 99 88 77 66",
                    company="Global Services",
                    status="active",
                    total_revenue=45000.0
                ),
            ]
            
            db.add_all(sample_customers)
            db.commit()
            
            # Add sample notes
            sample_notes = [
                Note(
                    customer_id=1,
                    title="Premier contact",
                    content="Marie a contacté notre équipe pour une démonstration de notre solution. Elle est très intéressée par les fonctionnalités d'automatisation."
                ),
                Note(
                    customer_id=1,
                    title="Négociation contrat",
                    content="Discussion sur les termes du contrat. Marie souhaite une réduction de 10% pour un engagement annuel."
                ),
                Note(
                    customer_id=2,
                    title="Problème technique résolu",
                    content="Jean a signalé un bug dans l'intégration API. Notre équipe technique a résolu le problème en 24h."
                ),
                Note(
                    customer_id=3,
                    title="Intérêt pour le produit",
                    content="Sophie a découvert notre produit via LinkedIn. Elle cherche une solution pour améliorer la productivité de son équipe."
                ),
                Note(
                    customer_id=5,
                    title="Renouvellement contrat",
                    content="Isabelle est très satisfaite du service. Elle souhaite renouveler pour 2 ans et ajouter 5 licences supplémentaires."
                ),
            ]
            
            db.add_all(sample_notes)
            db.commit()
            
            # Add sample interactions
            sample_interactions = [
                Interaction(
                    customer_id=1,
                    interaction_type="meeting",
                    subject="Démonstration produit",
                    description="Présentation complète de la solution à Marie et son équipe",
                    outcome="Très positif, demande de devis"
                ),
                Interaction(
                    customer_id=1,
                    interaction_type="email",
                    subject="Envoi du devis",
                    description="Devis envoyé suite à la démonstration",
                    outcome="En attente de réponse"
                ),
                Interaction(
                    customer_id=2,
                    interaction_type="support",
                    subject="Ticket #1234",
                    description="Support technique pour l'intégration API",
                    outcome="Résolu"
                ),
                Interaction(
                    customer_id=5,
                    interaction_type="call",
                    subject="Appel de suivi trimestriel",
                    description="Point régulier avec Isabelle sur l'utilisation du service",
                    outcome="Satisfaction confirmée, intérêt pour nouvelles fonctionnalités"
                ),
            ]
            
            db.add_all(sample_interactions)
            db.commit()
            
            print("✓ Sample data created successfully!")
    except Exception as e:
        print(f"Error creating sample data: {e}")
    finally:
        db.close()


if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host=settings.API_HOST,
        port=settings.API_PORT,
        reload=True
    )
