"""
Comprehensive skill taxonomy covering 20+ domains.
Used for skill extraction and matching.
"""

# Domain -> list of skills (lowercase normalized)
SKILL_TAXONOMY = {
    "programming_languages": [
        "python", "java", "javascript", "typescript", "c++", "c#", "c", "go", "golang",
        "rust", "kotlin", "swift", "scala", "ruby", "php", "perl", "r", "matlab",
        "bash", "shell", "powershell", "groovy", "dart", "lua", "haskell", "elixir",
        "erlang", "clojure", "f#", "fortran", "cobol", "assembly", "vba", "sas"
    ],
    "web_frontend": [
        "react", "reactjs", "react.js", "angular", "angularjs", "vue", "vuejs", "vue.js",
        "next.js", "nextjs", "nuxt.js", "svelte", "html", "html5", "css", "css3",
        "sass", "scss", "less", "bootstrap", "tailwind", "tailwindcss", "material ui",
        "chakra ui", "redux", "zustand", "mobx", "webpack", "vite", "babel", "jquery",
        "d3.js", "three.js", "gatsby", "remix", "storybook", "figma", "webgl"
    ],
    "web_backend": [
        "fastapi", "django", "flask", "express", "expressjs", "node.js", "nodejs",
        "spring boot", "spring", "rails", "ruby on rails", "laravel", "asp.net",
        ".net core", ".net", "nestjs", "gin", "fiber", "echo", "actix", "rocket",
        "grpc", "graphql", "rest api", "restful api", "websocket", "microservices",
        "soap", "oauth", "jwt", "openapi", "swagger"
    ],
    "databases": [
        "postgresql", "postgres", "mysql", "sqlite", "mongodb", "redis", "elasticsearch",
        "cassandra", "dynamodb", "firestore", "firebase", "oracle", "sql server",
        "mariadb", "neo4j", "influxdb", "clickhouse", "snowflake", "bigquery",
        "hbase", "couchdb", "supabase", "planetscale", "cockroachdb", "sql",
        "nosql", "vector database", "pinecone", "weaviate", "chroma", "qdrant"
    ],
    "cloud_devops": [
        "aws", "azure", "gcp", "google cloud", "docker", "kubernetes", "k8s",
        "terraform", "ansible", "jenkins", "gitlab ci", "github actions", "circleci",
        "travis ci", "helm", "istio", "prometheus", "grafana", "elk stack",
        "logstash", "kibana", "nginx", "apache", "linux", "unix", "ci/cd",
        "devops", "sre", "infrastructure as code", "iac", "cloudformation",
        "pulumi", "argocd", "fluxcd", "datadog", "new relic", "splunk"
    ],
    "machine_learning": [
        "machine learning", "ml", "deep learning", "neural networks", "nlp",
        "natural language processing", "computer vision", "cv", "reinforcement learning",
        "supervised learning", "unsupervised learning", "semi-supervised learning",
        "transfer learning", "generative ai", "gen ai", "llm", "large language models",
        "transformers", "bert", "gpt", "t5", "diffusion models", "gan",
        "random forest", "xgboost", "lightgbm", "catboost", "svm", "decision tree",
        "linear regression", "logistic regression", "clustering", "pca",
        "dimensionality reduction", "feature engineering", "model deployment",
        "mlops", "a/b testing", "recommendation systems", "anomaly detection"
    ],
    "ml_frameworks": [
        "tensorflow", "pytorch", "keras", "scikit-learn", "sklearn", "hugging face",
        "transformers", "langchain", "llamaindex", "openai", "anthropic", "cohere",
        "spacy", "nltk", "gensim", "fastai", "jax", "flax", "paddle", "mxnet",
        "onnx", "tensorrt", "triton", "ray", "dask", "spark ml", "h2o"
    ],
    "data_engineering": [
        "apache spark", "spark", "apache kafka", "kafka", "apache flink", "flink",
        "hadoop", "hive", "pig", "airflow", "apache airflow", "dbt", "prefect",
        "luigi", "etl", "elt", "data pipeline", "data warehouse", "data lake",
        "data lakehouse", "databricks", "delta lake", "iceberg", "arrow",
        "pandas", "numpy", "polars", "dask", "vaex", "data modeling",
        "schema design", "stream processing", "batch processing"
    ],
    "mobile": [
        "android", "ios", "react native", "flutter", "xamarin", "ionic",
        "swift", "objective-c", "kotlin", "java android", "swiftui",
        "jetpack compose", "android studio", "xcode", "expo"
    ],
    "testing": [
        "unit testing", "integration testing", "e2e testing", "test automation",
        "pytest", "junit", "jest", "mocha", "cypress", "selenium", "playwright",
        "testng", "robot framework", "postman", "soapui", "load testing",
        "performance testing", "tdd", "bdd", "cucumber", "mockito"
    ],
    "security": [
        "cybersecurity", "penetration testing", "ethical hacking", "owasp",
        "vulnerability assessment", "siem", "soc", "network security",
        "application security", "cloud security", "identity management",
        "zero trust", "ssl/tls", "encryption", "cryptography", "firewalls",
        "ids/ips", "devsecops", "cve", "threat modeling", "nmap", "metasploit"
    ],
    "soft_skills": [
        "communication", "leadership", "teamwork", "problem solving", "critical thinking",
        "project management", "time management", "collaboration", "agile", "scrum",
        "kanban", "jira", "confluence", "documentation", "mentoring", "analytical",
        "strategic thinking", "stakeholder management", "presentation skills"
    ],
    "finance_data": [
        "financial modeling", "valuation", "excel", "vba", "bloomberg terminal",
        "risk management", "portfolio management", "quantitative analysis",
        "algorithmic trading", "derivatives", "equity research", "investment banking",
        "financial analysis", "accounting", "gaap", "ifrs", "power bi",
        "tableau", "qlikview", "looker", "data visualization"
    ],
    "design": [
        "figma", "sketch", "adobe xd", "photoshop", "illustrator", "indesign",
        "ui design", "ux design", "ui/ux", "wireframing", "prototyping",
        "user research", "design systems", "accessibility", "a11y",
        "motion design", "after effects", "invision", "zeplin"
    ],
    "project_management": [
        "pmp", "prince2", "agile", "scrum", "kanban", "lean", "six sigma",
        "project planning", "risk management", "budget management", "stakeholder management",
        "ms project", "jira", "asana", "trello", "monday.com", "notion",
        "product management", "product owner", "roadmap", "okrs", "kpis"
    ],
    "networking": [
        "tcp/ip", "dns", "dhcp", "http/https", "ftp", "ssh", "vpn", "bgp",
        "ospf", "routing", "switching", "load balancing", "cdn", "sdn",
        "cisco", "juniper", "fortinet", "network monitoring", "wireshark",
        "packet analysis", "subnetting", "vlan", "mpls"
    ],
}

# Flatten all skills into a single set for quick lookup
ALL_SKILLS = set()
for domain_skills in SKILL_TAXONOMY.values():
    ALL_SKILLS.update([s.lower() for s in domain_skills])

# Skill aliases / normalization map
SKILL_ALIASES = {
    "react.js": "react",
    "reactjs": "react",
    "node.js": "nodejs",
    "vue.js": "vuejs",
    "next.js": "nextjs",
    "sklearn": "scikit-learn",
    "k8s": "kubernetes",
    "gcp": "google cloud",
    "postgres": "postgresql",
    "ml": "machine learning",
    "dl": "deep learning",
    "nlp": "natural language processing",
    "cv": "computer vision",
    "llm": "large language models",
    "gen ai": "generative ai",
    "genai": "generative ai",
    "ai": "artificial intelligence",
    "restful api": "rest api",
    "rest": "rest api",
    "oop": "object oriented programming",
    "ci/cd": "ci cd",
    "devops": "devops",
    "aws lambda": "aws",
    "aws s3": "aws",
    "aws ec2": "aws",
    "azure devops": "azure",
    "gke": "kubernetes",
    "eks": "kubernetes",
}

# Education levels for ranking
EDUCATION_HIERARCHY = {
    "phd": 5,
    "ph.d": 5,
    "doctorate": 5,
    "masters": 4,
    "master": 4,
    "mtech": 4,
    "msc": 4,
    "mba": 4,
    "me": 4,
    "bachelors": 3,
    "bachelor": 3,
    "btech": 3,
    "be": 3,
    "bsc": 3,
    "bca": 3,
    "bcom": 2,
    "ba": 2,
    "diploma": 2,
    "associate": 2,
    "high school": 1,
    "12th": 1,
    "10th": 0,
}

# Degree fields for domain relevance
CS_FIELDS = [
    "computer science", "information technology", "software engineering",
    "computer engineering", "it", "cse", "electronics", "electrical",
    "data science", "artificial intelligence", "machine learning",
    "information systems", "cyber security", "network engineering"
]

def normalize_skill(skill: str) -> str:
    """Normalize a skill string to canonical form."""
    skill_lower = skill.lower().strip()
    return SKILL_ALIASES.get(skill_lower, skill_lower)
