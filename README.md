# Analogy Maker 🔗

> *Discover unexpected connections between any concepts using AI-powered semantic analysis*

An interactive tool that generates meaningful analogies between arbitrary concepts using embedding-based semantic analysis. Built on the mathematical framework from "Topology of Novelty: Toward a Mathematical Framework for Creative Emergence."

## What It Does

The Analogy Maker uses semantic embeddings to dynamically discover characteristics of concepts and generate three types of analogies:

🎯 **Characteristic-based**: Explores shared or contrasting properties  
🏗️ **Structural**: Examines organizational patterns and relationships  
⚙️ **Functional**: Investigates how concepts solve problems in their domains

## ⚡ Quick Start

### Installation
```bash
# Core dependencies
pip install numpy scipy scikit-learn

# For semantic embeddings (recommended)
pip install sentence-transformers

# Optional: OpenAI embeddings
pip install openai
```

### Basic Usage
```python
from interactive_analogy_maker import AnalogyMaker

# Create the analogy maker
tool = AnalogyMaker()

# Analyze connections between any two concepts
tool.analyze_two_concepts("telescope", "poetry")
```

### Example Output
```
🔬 ANALYZING CONNECTION BETWEEN 'Telescope' AND 'Poetry'...
📊 CONNECTION STRENGTH: 0.167
🌟 Surprising/Novel Connection!

🎯 ANALOGICAL CONNECTIONS:
1. Telescope embodies machine functionality while poetry represents artistic craftsmanship - both excel through specialized adaptation to their specific purposes
2. Both share structural parallels - telescope operates through machine organization while poetry functions via artistic arrangement  
3. While telescope operates through machine mechanisms and poetry functions via artistic processes, each represents a distinct approach to solving problems in their domain

💡 POTENTIAL HYBRID CONCEPT:
A hybrid concept combining telescope's machine qualities with poetry's artistic characteristics
```

## 🔬 How It Works

### Embedding-Based Discovery
- Uses semantic embeddings to probe concepts with characteristic vocabularies
- Discovers properties like "telescope → machine" and "poetry → artistic"
- No hardcoded domain mappings - relies entirely on learned semantic relationships

### Dynamic Characteristic Detection
- Compares concepts against a comprehensive set of probe characteristics
- Identifies the strongest semantic similarities automatically
- Handles arbitrary concept pairs without pre-programmed knowledge

### Three Analogy Types
1. **Characteristic Analogies**: Focus on discovered properties and their relationships
2. **Structural Analogies**: Explore how concepts organize and arrange their components  
3. **Functional Analogies**: Examine the problem-solving approaches each concept represents

## 🎯 Use Cases

### Creative Exploration
```python
tool.analyze_two_concepts("origami", "computer_programming")
# Discovers: both involve precise folding/structuring of simple elements into complex forms
```

### Educational Applications
```python
tool.analyze_two_concepts("photosynthesis", "solar_panels")
# Reveals: both convert light energy through specialized structures and systematic processes
```

### Research & Innovation
```python
tool.analyze_two_concepts("quantum_entanglement", "jazz_improvisation")
# Finds: both demonstrate emergent coordination without central control
```

### Cross-Domain Insights
```python
tool.analyze_two_concepts("machine_learning", "cooking")
# Shows: both involve iterative refinement, pattern recognition, and optimization
```

## 🏗️ Architecture

### Core Components
- **`surprise_topology.py`**: Mathematical framework for measuring conceptual surprise
- **`embedding_interface.py`**: Integration with semantic embedding providers
- **`interactive_analogy_maker.py`**: Main tool with characteristic discovery and analogy generation

### Key Features
- **No Hardcoding**: All analysis based on embedding similarities
- **Universal Compatibility**: Works with any concept pair
- **Multiple Embedding Providers**: Supports sentence-transformers, OpenAI, and custom providers
- **Real-time Analysis**: Instant characteristic discovery and analogy generation

## 🚀 Advanced Usage

### Using Different Embedding Providers
```python
from embedding_interface import OpenAIEmbeddingProvider

# Use OpenAI embeddings (requires API key)
provider = OpenAIEmbeddingProvider(api_key="your-key")
tool = AnalogyMaker(embedding_provider=provider)
```

### Batch Analysis
```python
concepts = ["telescope", "poetry", "quantum_physics", "cooking"]
for i, concept1 in enumerate(concepts):
    for concept2 in concepts[i+1:]:
        print(f"\n--- {concept1} vs {concept2} ---")
        tool.analyze_two_concepts(concept1, concept2)
```

## 📚 Theoretical Foundation

This tool implements concepts from the mathematical framework of creative emergence:

- **Surprise Distance**: Measures semantic unexpectedness between concepts
- **Embedding Space Topology**: Treats concepts as points in high-dimensional semantic space  
- **Dynamic Characteristic Discovery**: Uses probe concepts to explore semantic neighborhoods
- **Category-Theoretic Analogies**: Generates structural mappings between concept domains

## 🤝 Contributing

Contributions welcome! Areas for improvement:

- **New Embedding Providers**: Integration with additional semantic models
- **Analogy Types**: Novel approaches to generating conceptual connections
- **Performance**: Optimizations for large-scale concept analysis
- **Applications**: Domain-specific tools and use cases

## 📜 License

MIT License - Free to use for research, education, and commercial applications.

---

*"The best analogies reveal hidden structures that connect seemingly unrelated domains."* 🌟