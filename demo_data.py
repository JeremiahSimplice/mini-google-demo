"""
Enhanced demo crawler with realistic Google-like content for showcasing effectiveness
"""

import random
import time
from typing import List, Dict
from src.crawler import Document


class DemoDataGenerator:
    """Generate realistic demo data similar to Google search results"""
    
    # Realistic content templates
    TECH_SITES = [
        "github.com", "stackoverflow.com", "medium.com", "dev.to", 
        "hashnode.com", "freecodecamp.org", "geeksforgeeks.org", 
        "w3schools.com", "mozilla.org", "python.org", "nodejs.org"
    ]
    
    TOPICS = {
        "Python": [
            "Python is a high-level programming language known for its simplicity and readability",
            "Learn Python programming with comprehensive tutorials and examples",
            "Python libraries for data science: NumPy, Pandas, Scikit-learn",
            "Python web development with Django and Flask frameworks",
            "Advanced Python: decorators, generators, context managers",
            "Python best practices: PEP 8, testing, documentation",
            "Machine learning with Python and TensorFlow",
            "Python for automation and scripting tasks",
        ],
        "JavaScript": [
            "JavaScript is the programming language of the web browser",
            "Learn JavaScript fundamentals: variables, functions, objects",
            "React.js: A JavaScript library for building user interfaces",
            "Node.js: JavaScript runtime for server-side development",
            "Asynchronous JavaScript: promises, async/await, callbacks",
            "JavaScript ES6+ features: arrow functions, destructuring, modules",
            "Web development with JavaScript frameworks: Vue, Angular, Svelte",
            "JavaScript performance optimization techniques",
        ],
        "Web Development": [
            "Web development guide: frontend, backend, and full-stack",
            "HTML and CSS fundamentals for web development",
            "Responsive web design for mobile and desktop",
            "Web accessibility standards and best practices",
            "Progressive web apps: PWA development",
            "Web security: HTTPS, CORS, authentication, authorization",
            "Performance optimization for web applications",
            "Testing web applications: unit, integration, E2E tests",
        ],
        "Data Science": [
            "Data science tutorial: from data collection to visualization",
            "Machine learning algorithms: supervised vs unsupervised learning",
            "Data analysis with Python: Pandas and NumPy",
            "Data visualization with Matplotlib and Seaborn",
            "Big data processing with Apache Spark",
            "Statistical analysis and hypothesis testing",
            "Deep learning with neural networks and TensorFlow",
            "Natural language processing (NLP) applications",
        ],
        "Machine Learning": [
            "Machine learning introduction: concepts and algorithms",
            "Supervised learning: regression and classification",
            "Unsupervised learning: clustering and dimensionality reduction",
            "Deep learning: convolutional and recurrent neural networks",
            "Transfer learning and fine-tuning pre-trained models",
            "Machine learning model evaluation and validation",
            "Feature engineering for machine learning",
            "Production ML: deploying models and monitoring performance",
        ],
        "Artificial Intelligence": [
            "Artificial intelligence applications in business and industry",
            "Natural language processing: understanding human language",
            "Computer vision: image recognition and object detection",
            "Reinforcement learning: training agents to make decisions",
            "AI ethics and responsible AI development",
            "Large language models and generative AI",
            "AI in healthcare: diagnosis and treatment prediction",
            "Autonomous systems and robotics",
        ],
        "Cloud Computing": [
            "Cloud computing platforms: AWS, Azure, Google Cloud",
            "Infrastructure as a Service (IaaS) and Platform as a Service (PaaS)",
            "Containerization with Docker and Kubernetes",
            "Serverless computing: Lambda, Functions, Cloud Functions",
            "Cloud databases and storage solutions",
            "Cloud security best practices",
            "Multi-cloud and hybrid cloud strategies",
            "Cost optimization for cloud infrastructure",
        ],
        "DevOps": [
            "DevOps practices: continuous integration and deployment",
            "Docker containerization for application deployment",
            "Kubernetes orchestration for container management",
            "Infrastructure as Code: Terraform, CloudFormation",
            "Monitoring and logging with ELK stack",
            "GitOps: managing infrastructure with version control",
            "DevOps tools: Jenkins, GitLab CI, GitHub Actions",
            "Incident response and disaster recovery",
        ],
        "Database": [
            "SQL databases: PostgreSQL, MySQL, Oracle",
            "NoSQL databases: MongoDB, Cassandra, Redis",
            "Database design and normalization",
            "Query optimization and indexing strategies",
            "Database scaling: sharding and replication",
            "ACID transactions and eventual consistency",
            "Database backup and recovery procedures",
            "Time-series databases for IoT and metrics",
        ],
        "API Development": [
            "REST API design principles and best practices",
            "Building APIs with Flask, Django, and FastAPI",
            "GraphQL for flexible API queries",
            "API authentication: OAuth2 and JWT tokens",
            "API rate limiting and caching strategies",
            "API versioning and backward compatibility",
            "API documentation with Swagger and OpenAPI",
            "Microservices architecture and API gateways",
        ],
    }
    
    @staticmethod
    def generate_demo_documents(num_docs: int = 10000) -> List[Document]:
        """Generate realistic demo documents as Document objects"""
        documents = []
        doc_id = 1
        
        for topic, contents in DemoDataGenerator.TOPICS.items():
            docs_per_topic = num_docs // len(DemoDataGenerator.TOPICS)
            
            for i in range(docs_per_topic):
                # Vary content
                content = random.choice(contents)
                site = random.choice(DemoDataGenerator.TECH_SITES)
                
                # Create realistic title
                title = f"{topic} - {content[:50]}..."
                
                # Create realistic URL
                url = f"https://{site}/{topic.lower().replace(' ', '-')}/article-{i+1}"
                
                # Create body with headings
                headings = [f"{topic} Guide", f"Learn {topic}", "Best Practices"]
                body = f"{content}\n\nThis is a comprehensive article about {topic}."
                
                # Create document object
                doc = Document(
                    url=url,
                    title=title,
                    headings=headings,
                    body=body,
                    links=[],  # No links for demo
                    timestamp=time.time() - random.randint(0, 86400 * 365)
                )
                
                documents.append(doc)
                doc_id += 1
                
                if doc_id > num_docs:
                    break
            
            if doc_id > num_docs:
                break
        
        return documents[:num_docs]


def generate_showcase_corpus(num_docs: int = 10000) -> List[Document]:
    """Generate showcase corpus for demo"""
    return DemoDataGenerator.generate_demo_documents(num_docs)


if __name__ == '__main__':
    # Test generation
    docs = generate_showcase_corpus(100)
    print(f"Generated {len(docs)} demo documents")
    print(f"\nSample document:")
    print(f"  Title: {docs[0]['title']}")
    print(f"  URL: {docs[0]['url']}")
    print(f"  Snippet: {docs[0]['snippet']}")
