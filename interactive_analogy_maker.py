"""
Interactive Analogy Maker: Personal Creativity Assistant

This interactive tool helps users discover surprising analogies and novel combinations
for their own concepts, explained in plain English.
"""

import os
import re
from typing import List, Dict
from embedding_interface import SurpriseTopologySystem, MockEmbeddingProvider

# Suppress warnings for cleaner output
os.environ['TOKENIZERS_PARALLELISM'] = 'false'

try:
    from embedding_interface import SentenceTransformerProvider
    provider = SentenceTransformerProvider("all-MiniLM-L6-v2")
    provider_name = "real semantic understanding"
    using_real_embeddings = True
except ImportError:
    provider = MockEmbeddingProvider(dimensions=384, seed=42)
    provider_name = "simulated"
    using_real_embeddings = False

class AnalogyMaker:
    """Interactive creativity assistant for making analogies and novel combinations."""
    
    def __init__(self):
        self.system = SurpriseTopologySystem(provider)
        self.knowledge_base = self._build_knowledge_base()
        
    def _build_knowledge_base(self) -> Dict[str, List[str]]:
        """Build a diverse knowledge base for making analogies."""
        return {
            'nature': ['forest', 'ocean', 'mountain', 'desert', 'river', 'volcano', 'glacier', 'jungle', 'prairie', 'coral_reef'],
            'animals': ['lion', 'dolphin', 'eagle', 'ant', 'elephant', 'octopus', 'wolf', 'butterfly', 'shark', 'bee'],
            'technology': ['computer', 'smartphone', 'internet', 'robot', 'satellite', 'laser', 'GPS', 'blockchain', 'AI', 'VR'],
            'human_body': ['heart', 'brain', 'lungs', 'nervous_system', 'immune_system', 'skeleton', 'muscles', 'blood', 'eyes', 'hands'],
            'architecture': ['bridge', 'skyscraper', 'cathedral', 'castle', 'lighthouse', 'tunnel', 'dome', 'arch', 'foundation', 'blueprint'],
            'music': ['symphony', 'jazz', 'rhythm', 'harmony', 'melody', 'improvisation', 'composition', 'orchestra', 'solo', 'chorus'],
            'sports': ['basketball', 'chess', 'marathon', 'swimming', 'climbing', 'cycling', 'teamwork', 'strategy', 'endurance', 'precision'],
            'science': ['physics', 'chemistry', 'biology', 'astronomy', 'geology', 'evolution', 'gravity', 'energy', 'atoms', 'DNA'],
            'art': ['painting', 'sculpture', 'photography', 'dance', 'theater', 'poetry', 'creativity', 'expression', 'color', 'form'],
            'business': ['market', 'investment', 'innovation', 'leadership', 'competition', 'strategy', 'growth', 'partnership', 'brand', 'value'],
            'transportation': ['airplane', 'train', 'bicycle', 'ship', 'rocket', 'highway', 'navigation', 'journey', 'speed', 'fuel'],
            'weather': ['storm', 'rainbow', 'wind', 'rain', 'sunshine', 'clouds', 'lightning', 'seasons', 'temperature', 'pressure']
        }
    
    def welcome_user(self):
        """Welcome the user and explain what the tool does."""
        print("🌟 WELCOME TO THE ANALOGY MAKER!")
        print("=" * 50)
        print("This tool helps you discover surprising analogies and create novel combinations")
        print("for any concept you're trying to understand or explain.")
        print()
        print("🎯 What this tool can do:")
        print("• Find unexpected analogies that illuminate your concept from new angles")
        print("• Discover which existing ideas are most similar to yours")  
        print("• Create novel hybrid combinations that might inspire innovation")
        print("• Explain why certain analogies work better than others")
        print()
        if using_real_embeddings:
            print("✨ Using advanced semantic understanding for high-quality results!")
        else:
            print("📚 Using simulated understanding - install sentence-transformers for better results")
        print()
    
    def get_user_concept(self) -> str:
        """Get the main concept the user wants analogies for."""
        print("🎯 TELL ME ABOUT YOUR CONCEPT")
        print("-" * 30)
        
        while True:
            concept = input("What concept do you want to explore analogies for? ").strip()
            
            if not concept:
                print("Please enter a concept to explore!")
                continue
                
            if len(concept.split()) > 5:
                print("Try to keep it to a few words - like 'leadership' or 'machine learning'")
                continue
                
            return concept.lower().replace(" ", "_")
    
    def get_additional_context(self) -> List[str]:
        """Get additional related concepts from the user."""
        print("\n🔍 ADD SOME CONTEXT (Optional)")
        print("-" * 30)
        print("To make better analogies, you can add related concepts.")
        print("For example, if your concept is 'leadership', you might add:")
        print("'teamwork', 'decision making', 'influence', 'responsibility'")
        print()
        
        context_input = input("Enter related concepts (separated by commas, or press Enter to skip): ").strip()
        
        if not context_input:
            return []
            
        # Clean and process the input
        context_concepts = []
        for concept in context_input.split(','):
            clean_concept = concept.strip().lower().replace(" ", "_")
            if clean_concept and len(clean_concept) > 1:
                context_concepts.append(clean_concept)
        
        return context_concepts[:8]  # Limit to 8 concepts
    
    def choose_analogy_domains(self) -> List[str]:
        """Let user choose which domains to search for analogies."""
        print("\n🎨 CHOOSE ANALOGY DOMAINS")
        print("-" * 30)
        print("Which areas should I search for analogies? (You can choose multiple)")
        print()
        
        domains = list(self.knowledge_base.keys())
        for i, domain in enumerate(domains, 1):
            sample_concepts = ', '.join(self.knowledge_base[domain][:3])
            print(f"{i:2}. {domain.replace('_', ' ').title():15} (e.g., {sample_concepts})")
        
        print(f"{len(domains)+1:2}. all domains      (search everything!)")
        print()
        
        while True:
            choice = input("Enter numbers separated by commas (e.g., 1,3,7) or 'all': ").strip()
            
            if choice.lower() in ['all', str(len(domains)+1)]:
                return domains
            
            try:
                selected_numbers = [int(x.strip()) for x in choice.split(',')]
                selected_domains = []
                
                for num in selected_numbers:
                    if 1 <= num <= len(domains):
                        selected_domains.append(domains[num-1])
                    else:
                        print(f"Number {num} is out of range. Try again.")
                        break
                else:
                    if selected_domains:
                        return selected_domains
                    else:
                        print("Please select at least one domain.")
                        
            except ValueError:
                print("Please enter numbers separated by commas, or 'all'")
    
    def analyze_concept(self, user_concept: str, context_concepts: List[str], 
                       selected_domains: List[str]) -> Dict:
        """Analyze the user's concept and find analogies."""
        
        print(f"\n🔬 ANALYZING '{user_concept.replace('_', ' ').title()}'...")
        print("-" * 50)
        
        # Build the concept set
        all_concepts = [user_concept] + context_concepts
        
        # Add concepts from selected domains
        for domain in selected_domains:
            all_concepts.extend(self.knowledge_base[domain])
        
        # Remove duplicates while preserving order
        unique_concepts = []
        seen = set()
        for concept in all_concepts:
            if concept not in seen:
                unique_concepts.append(concept)
                seen.add(concept)
        
        print(f"🧠 Processing {len(unique_concepts)} concepts from {len(selected_domains)} domains...")
        
        # Add to system and analyze
        self.system.add_concepts(unique_concepts)
        
        # Find clusters
        n_clusters = min(max(3, len(selected_domains)), 8)
        clusters = self.system.discover_clusters(n_clusters=n_clusters)
        
        # Find which cluster contains the user's concept
        user_cluster = None
        for cluster in clusters:
            cluster_concepts = cluster['concepts']
            if user_concept in cluster_concepts:
                user_cluster = cluster
                break
        
        # Calculate novelty of user's concept
        other_concepts = [c for c in unique_concepts if c != user_concept]
        user_item = None
        for item in self.system.novelty_space.items:
            if item.content == user_concept:
                user_item = item
                break
        
        novelty_score = 0
        if user_item and other_concepts:
            other_items = [item for item in self.system.novelty_space.items if item.content in other_concepts]
            novelty_score = self.system.surprise_calc.novelty_value(user_item, other_items)
        
        return {
            'user_concept': user_concept,
            'context_concepts': context_concepts,
            'all_concepts': unique_concepts,
            'clusters': clusters,
            'user_cluster': user_cluster,
            'novelty_score': novelty_score,
            'selected_domains': selected_domains
        }
    
    def present_findings(self, analysis: Dict):
        """Present the analysis findings to the user."""
        
        user_concept = analysis['user_concept'].replace('_', ' ').title()
        
        print(f"\n🎉 DISCOVERIES ABOUT '{user_concept}'")
        print("=" * 60)
        
        # 1. Novelty assessment
        novelty = analysis['novelty_score']
        print("📊 NOVELTY ASSESSMENT:")
        
        if novelty > 0.8:
            print(f"🚀 Your concept is HIGHLY NOVEL (score: {novelty:.3f})")
            print("   This is quite unique - it stands apart from most other concepts!")
        elif novelty > 0.6:
            print(f"✨ Your concept is MODERATELY NOVEL (score: {novelty:.3f})")
            print("   It has distinctive qualities that make it interesting!")
        elif novelty > 0.4:
            print(f"🔍 Your concept has SOME NOVEL ASPECTS (score: {novelty:.3f})")
            print("   It shares similarities with other concepts but has unique features!")
        else:
            print(f"🤝 Your concept is WELL-CONNECTED (score: {novelty:.3f})")
            print("   It fits naturally into existing patterns - making analogies easier!")
        print()
        
        # 2. Natural family
        user_cluster = analysis['user_cluster']
        if user_cluster:
            cluster_concepts = [c.replace('_', ' ').title() for c in user_cluster['concepts'] if c != analysis['user_concept']]
            if cluster_concepts:
                print("👥 NATURAL FAMILY:")
                print(f"   Your concept naturally groups with: {', '.join(cluster_concepts[:5])}")
                if len(cluster_concepts) > 5:
                    print(f"   (and {len(cluster_concepts)-5} others)")
                print("   These share similar underlying patterns or purposes!")
                print()
        
        # 3. Find best analogies
        analogies = self.system.find_creative_analogies(num_analogies=6)
        
        # Filter to find analogies involving the user's concept
        relevant_analogies = []
        other_analogies = []
        
        for analogy in analogies:
            source_concepts = analogy.get('source_concepts', [])
            target_concepts = analogy.get('target_concepts', [])
            
            if (analysis['user_concept'] in source_concepts or 
                analysis['user_concept'] in target_concepts):
                relevant_analogies.append(analogy)
            else:
                other_analogies.append(analogy)
        
        # Show analogies involving user's concept
        if relevant_analogies:
            print("🎯 ANALOGIES FOR YOUR CONCEPT:")
            for i, analogy in enumerate(relevant_analogies[:3], 1):
                self._explain_analogy(analogy, analysis['user_concept'], i)
        
        # Show other interesting analogies
        if other_analogies:
            print("\n💡 OTHER SURPRISING CONNECTIONS DISCOVERED:")
            for i, analogy in enumerate(other_analogies[:2], 1):
                source = analogy['source_cluster'].replace('Cluster_', 'Group ')
                target = analogy['target_cluster'].replace('Cluster_', 'Group ')
                strength = analogy['instructive_potential']
                
                source_concepts = analogy.get('source_concepts', [])[:3]
                target_concepts = analogy.get('target_concepts', [])[:3]
                
                print(f"{i}. {source} ↔ {target} (strength: {strength:.3f})")
                if source_concepts and target_concepts:
                    source_clean = [c.replace('_', ' ').title() for c in source_concepts]
                    target_clean = [c.replace('_', ' ').title() for c in target_concepts]
                    print(f"   Connecting: {', '.join(source_clean)} with {', '.join(target_clean)}")
                
                # Create actual analogies between concepts from different groups
                if source_concepts and target_concepts:
                    source_concept = source_concepts[0].replace('_', ' ')
                    target_concept = target_concepts[0].replace('_', ' ')
                    cross_analogy = self._create_cross_domain_analogy(source_concept, target_concept, strength)
                    print(f"   → **{source_concept.title()}** is like **{target_concept.title()}**: {cross_analogy}")
                elif strength > 0.8:
                    print("   → These fields have surprisingly deep structural similarities!")
                elif strength > 0.6:
                    print("   → This reveals meaningful patterns that could inspire new ideas!")
                else:
                    print("   → An interesting connection worth exploring further!")
                print()
    
    def _explain_analogy(self, analogy: Dict, user_concept: str, number: int):
        """Create and explain a real analogy in user-friendly terms."""
        source_concepts = analogy.get('source_concepts', [])
        target_concepts = analogy.get('target_concepts', [])
        strength = analogy['instructive_potential']
        
        # Determine which side has the user's concept
        if user_concept in source_concepts:
            user_side_concepts = source_concepts
            analogy_concepts = target_concepts[:2]  # Use top 2 for cleaner analogies
        else:
            user_side_concepts = target_concepts  
            analogy_concepts = source_concepts[:2]
        
        if not analogy_concepts:
            return
        
        # Create actual analogies by finding the best single concept to compare with
        best_analogy_concept = analogy_concepts[0]
        
        # Generate the analogy explanation
        user_clean = user_concept.replace('_', ' ')
        analogy_clean = best_analogy_concept.replace('_', ' ')
        
        # Create structured analogies based on concept types
        analogy_text = self._generate_analogy_text(user_clean, analogy_clean, strength)
        
        print(f"{number}. {analogy_text}")
        print(f"   Strength: {strength:.3f}", end="")
        
        if strength > 0.8:
            print(" (Very Strong! 🔥)")
        elif strength > 0.6:
            print(" (Good! ✨)")
        else:
            print(" (Interesting! 🤔)")
        
        # Explain why the analogy works
        explanation = self._explain_analogy_reasoning(user_clean, analogy_clean, strength)
        print(f"   Why it works: {explanation}")
        print()
    
    def _generate_analogy_text(self, user_concept: str, analogy_concept: str, strength: float) -> str:
        """Generate analogy text using embedding-based characteristic discovery."""
        
        # Get characteristics for both concepts
        user_embeddings = self.system.embedding_provider.embed_texts([user_concept])
        analogy_embeddings = self.system.embedding_provider.embed_texts([analogy_concept])
        
        user_char_analysis = self._analyze_concept_characteristics(user_concept, user_embeddings[0])
        analogy_char_analysis = self._analyze_concept_characteristics(analogy_concept, analogy_embeddings[0])
        
        user_chars = user_char_analysis.get('characteristics', {})
        analogy_chars = analogy_char_analysis.get('characteristics', {})
        
        if not user_chars or not analogy_chars:
            return f"**{user_concept.title()}** is like **{analogy_concept}**: both represent distinct concepts with specialized properties revealed through embedding analysis"
        
        # Find shared characteristics
        shared_characteristics = []
        for char in user_chars:
            if char in analogy_chars:
                avg_score = (user_chars[char] + analogy_chars[char]) / 2
                if avg_score > 0.3:
                    shared_characteristics.append((char, avg_score))
        
        shared_characteristics.sort(key=lambda x: x[1], reverse=True)
        
        # Get top characteristics for each
        user_top = sorted(user_chars.items(), key=lambda x: x[1], reverse=True)[:3]
        analogy_top = sorted(analogy_chars.items(), key=lambda x: x[1], reverse=True)[:3]
        
        if shared_characteristics:
            # Build analogy around shared characteristics
            primary_shared = shared_characteristics[0][0]
            if len(shared_characteristics) > 1:
                secondary_shared = shared_characteristics[1][0]
                return f"**{user_concept.title()}** is like **{analogy_concept}**: both demonstrate {primary_shared} and {secondary_shared} qualities, showing how different forms can embody similar underlying principles"
            else:
                # Find distinctive characteristics
                user_distinctive = next((char for char, score in user_top if char != primary_shared), "specialized")
                analogy_distinctive = next((char for char, score in analogy_top if char != primary_shared), "unique")
                return f"**{user_concept.title()}** is like **{analogy_concept}**: both share {primary_shared} characteristics, though {user_concept} emphasizes {user_distinctive} aspects while {analogy_concept} highlights {analogy_distinctive} features"
        else:
            # Build analogy around complementary differences
            user_primary = user_top[0][0] if user_top else "distinct"
            analogy_primary = analogy_top[0][0] if analogy_top else "specialized" 
            return f"**{user_concept.title()}** is like **{analogy_concept}**: both represent optimized solutions in their domains - {user_concept} through {user_primary} approaches and {analogy_concept} via {analogy_primary} methods, showing how different strategies can achieve effectiveness"
    
    
    def _explain_analogy_reasoning(self, user_concept: str, analogy_concept: str, strength: float) -> str:
        """Explain why the analogy works."""
        
        if strength > 0.8:
            return f"Both {user_concept} and {analogy_concept} share fundamental structural patterns - they operate through similar principles even in different contexts"
        elif strength > 0.6:
            return f"The relationship between {user_concept} and {analogy_concept} reveals meaningful parallels in how they function and develop"
        else:
            return f"While {user_concept} and {analogy_concept} seem different on the surface, they both involve similar underlying processes"
    
    def offer_hybrid_concepts(self, analysis: Dict):
        """Offer to create hybrid concepts combining user's concept with others."""
        
        print("⚗️  CREATE NOVEL COMBINATIONS?")
        print("-" * 40)
        print("I can create hybrid concepts by combining your concept with others!")
        print("This might spark ideas for innovation or new applications.")
        print()
        
        response = input("Would you like to explore hybrid combinations? (y/n): ").strip().lower()
        
        if response not in ['y', 'yes']:
            return
        
        print("\n🧪 CREATING HYBRID CONCEPTS...")
        
        user_concept = analysis['user_concept']
        all_concepts = analysis['all_concepts']
        
        # Find concepts from different domains for interesting combinations
        interesting_combinations = []
        
        for domain in analysis['selected_domains']:
            domain_concepts = [c for c in self.knowledge_base[domain] 
                             if c in all_concepts and c != user_concept]
            
            if domain_concepts:
                # Pick 2-3 concepts from this domain
                selected = domain_concepts[:3]
                try:
                    blend_result = self.system.create_conceptual_blend(
                        [user_concept], selected, f"{user_concept}_{domain}_blend"
                    )
                    
                    if blend_result and 'blend_concepts' in blend_result:
                        novel_blends = [c for c in blend_result['blend_concepts'] if 'Blend:' in c]
                        if novel_blends:
                            interesting_combinations.append({
                                'domain': domain,
                                'concepts': selected,
                                'blends': novel_blends[:2]  # Top 2
                            })
                            
                except Exception:
                    continue  # Skip failed blends
        
        if interesting_combinations:
            print("\n🌟 NOVEL HYBRID CONCEPTS CREATED:")
            
            for combo in interesting_combinations[:4]:  # Show top 4
                domain_raw = combo['domain']  # Keep original domain for processing
                domain_display = domain_raw.replace('_', ' ').title()
                print(f"\n💡 {analysis['user_concept'].replace('_', ' ').title()} + {domain_display}:")
                
                for blend in combo['blends']:
                    clean_blend = blend.replace('Blend: ', '').replace(' + ', ' + ')
                    
                    # Extract the two concepts being blended
                    parts = clean_blend.split(' + ')
                    if len(parts) == 2:
                        concept1 = parts[0].strip()
                        concept2 = parts[1].strip()
                        
                        # Create an analogy for the hybrid using the original domain name
                        hybrid_analogy = self._create_hybrid_analogy(concept1, concept2, domain_raw)
                        print(f"   🔬 **{clean_blend}** is like {hybrid_analogy}")
                        
                        # Add creative interpretation
                        self._interpret_blend(blend, domain_raw)
                    else:
                        print(f"   → {clean_blend}")
                        self._interpret_blend(blend, domain_raw)
        else:
            print("🤔 The hybrid generation didn't produce clear results with this concept set.")
            print("   This is normal - some concepts blend better than others!")
    
    def _create_hybrid_analogy(self, concept1: str, concept2: str, domain: str) -> str:
        """Create analogies for hybrid concepts."""
        
        # Specific hybrid analogies based on common combinations
        hybrid_analogies = {
            # Nature + Technology combinations
            ('forest', 'network'): "a living internet where each tree is a server connected through underground root systems that share resources and information",
            ('ocean', 'data'): "a vast digital sea where currents of information flow in predictable patterns, with deep repositories and surface-level interactions",
            ('mountain', 'security'): "a fortress that grows stronger over time, with multiple defensive layers and strategic high-ground advantages",
            ('river', 'process'): "a natural workflow that carves the most efficient path, adapting to obstacles while maintaining steady forward momentum",
            
            # Animals + Business combinations  
            ('ant', 'organization'): "a superorganism where individual workers follow simple rules that create complex, efficient collective intelligence",
            ('wolf', 'team'): "a pack that combines individual strengths into coordinated group tactics, with clear hierarchy and shared purpose",
            ('bee', 'communication'): "a hive mind that uses precise signals to coordinate complex activities across distributed networks",
            ('dolphin', 'collaboration'): "an intelligent pod that combines playful creativity with sophisticated group problem-solving abilities",
            
            # Music + Science combinations
            ('symphony', 'research'): "a complex composition where different instruments (methods) harmonize to create discoveries greater than their individual contributions",
            ('jazz', 'innovation'): "an improvisation session where structured knowledge provides the foundation for spontaneous creative breakthroughs",
            ('rhythm', 'process'): "a steady beat that coordinates different elements in precise timing to achieve smooth, predictable outcomes",
            
            # Architecture + Ideas combinations
            ('bridge', 'communication'): "a connection structure that spans the gap between different perspectives, designed to handle heavy traffic in both directions",
            ('foundation', 'learning'): "a deep, invisible support system that may seem boring but enables everything else to be built safely on top",
            ('lighthouse', 'leadership'): "a beacon that remains steady during storms while providing clear navigation signals to guide others safely"
        }
        
        # Check for specific combinations
        key1 = (concept1.lower(), concept2.lower())
        key2 = (concept2.lower(), concept1.lower())
        
        if key1 in hybrid_analogies:
            return hybrid_analogies[key1]
        elif key2 in hybrid_analogies:
            return hybrid_analogies[key2]
        
        # Generate domain-based hybrid analogies
        return self._generate_domain_hybrid_analogy(concept1, concept2, domain)
    
    def _generate_domain_hybrid_analogy(self, concept1: str, concept2: str, domain: str) -> str:
        """Generate hybrid analogies based on domain patterns."""
        
        # Create meaningful analogies based on what the hybrid would actually do/be
        user_concept_clean = concept1.replace('_', ' ')
        domain_concept_clean = concept2.replace('_', ' ')
        
        
        if domain == 'nature':
            if concept2.lower() == 'ocean':
                return f"a vast strategic sea where ideas flow in deep currents, with surface innovations and profound depths of untapped potential"
            elif concept2.lower() == 'forest':
                return f"an interconnected ecosystem where strategic ideas grow organically, sharing resources and creating emergent collaborative networks"
            elif concept2.lower() == 'mountain':
                return f"a strategic peak that provides commanding perspective over the business landscape, built through layers of accumulated wisdom"
            elif concept2.lower() == 'river':
                return f"a flowing innovation stream that adapts its path around obstacles while maintaining steady progress toward strategic goals"
            elif concept2.lower() == 'desert':
                return f"a resilient strategic environment that thrives with minimal resources while adapting to harsh competitive conditions"
            elif concept2.lower() == 'volcano':
                return f"a powerful strategic force that builds pressure over time, then creates transformative breakthroughs that reshape the landscape"
            elif concept2.lower() == 'glacier':
                return f"a slow but unstoppable strategic force that gradually shapes entire markets through persistent, methodical advancement"
            else:
                return f"a natural system where {user_concept_clean} adapts and evolves like {domain_concept_clean}, responding to environmental changes while maintaining core strengths"
        
        elif domain == 'animals':
            if concept2.lower() == 'dolphin':
                return f"an intelligent strategic navigator that combines playful experimentation with sophisticated pattern recognition and group coordination"
            elif concept2.lower() == 'lion':
                return f"a strategic alpha that protects the organizational pride while making decisive moves to secure territory and resources"
            elif concept2.lower() == 'ant':
                return f"a collective intelligence system where small strategic actions coordinate to build remarkable organizational achievements"
            elif concept2.lower() == 'eagle':
                return f"a strategic predator that soars above the competition to spot opportunities, then strikes with precision and perfect timing"
            elif concept2.lower() == 'wolf':
                return f"a strategic pack leader that combines individual strength with coordinated group tactics for maximum competitive advantage"
            elif concept2.lower() == 'bee':
                return f"a strategic hive mind that uses precise communication to coordinate complex organizational activities across distributed networks"
            elif concept2.lower() == 'elephant':
                return f"a strategic giant with long memory that draws on accumulated wisdom while maintaining protective group loyalty"
            elif concept2.lower() == 'octopus':
                return f"a strategic shape-shifter that adapts to any environment while coordinating multiple simultaneous complex operations"
            else:
                return f"a strategic creature that exhibits the {self._get_animal_quality(concept2)} instincts of a {domain_concept_clean} while pursuing business objectives"
        
        elif domain == 'technology':
            if concept2.lower() == 'computer':
                return f"a strategic processing system that analyzes vast amounts of market data to execute complex business algorithms with precision"
            elif concept2.lower() == 'internet':
                return f"a strategic network that connects dispersed resources and ideas, enabling instant coordination across global business ecosystems"
            elif concept2.lower() == 'smartphone':
                return f"a strategic command center that puts multiple business capabilities in one integrated platform, accessible anywhere"
            elif concept2.lower() in ['ai', 'artificial_intelligence']:
                return f"an intelligent strategic advisor that learns from patterns and data to make increasingly sophisticated business decisions"
            elif concept2.lower() == 'robot':
                return f"a strategic automation system that executes complex business processes with precision while adapting to changing conditions"
            elif concept2.lower() == 'satellite':
                return f"a strategic communication hub positioned above the competition to provide global oversight and instant connectivity"
            elif concept2.lower() == 'blockchain':
                return f"a strategic trust network that creates transparent, unchangeable records while eliminating the need for central authority"
            else:
                return f"a strategic system that processes {user_concept_clean} with the {self._get_tech_quality(concept2)} efficiency of {domain_concept_clean}"
        
        elif domain == 'human_body':
            if concept2.lower() == 'brain':
                return f"a strategic command center that processes complex information, stores learned patterns, and coordinates multiple business functions simultaneously"
            elif concept2.lower() == 'heart':
                return f"a strategic pulse that pumps vital resources throughout the organization, maintaining steady rhythm while adapting to changing demands"
            elif concept2.lower() == 'nervous_system':
                return f"a strategic communication network that instantly transmits signals between different parts of the organization for coordinated response"
            elif concept2.lower() == 'immune_system':
                return f"a strategic defense mechanism that identifies threats, learns from attacks, and builds organizational resilience over time"
            elif concept2.lower() == 'lungs':
                return f"a strategic breathing system that filters and processes essential business resources while maintaining sustainable operational rhythm"
            elif concept2.lower() == 'spine':
                return f"a strategic backbone that provides structural integrity and supports all other business functions through consistent core principles"
            else:
                return f"a strategic organism where {user_concept_clean} functions like the {domain_concept_clean}, essential for organizational health and performance"
        
        elif domain == 'architecture':
            if concept2.lower() == 'bridge':
                return f"a strategic connection that spans gaps between different business areas, designed to handle heavy traffic and enable smooth transitions"
            elif concept2.lower() == 'foundation':
                return f"a strategic base that remains invisible but supports all organizational growth, engineered to handle increasing weight and complexity"
            elif concept2.lower() == 'lighthouse':
                return f"a strategic beacon that provides clear guidance during market storms while maintaining steady visibility for navigation"
            elif concept2.lower() == 'skyscraper':
                return f"a strategic tower that maximizes vertical growth potential while maintaining solid foundation and efficient internal systems"
            elif concept2.lower() == 'cathedral':
                return f"a strategic masterpiece built over generations, combining inspiring vision with meticulous attention to architectural detail"
            else:
                return f"a strategic structure that incorporates the {self._get_architecture_quality(concept2)} design principles of {domain_concept_clean}"
        
        elif domain == 'music':
            if concept2.lower() == 'jazz':
                return f"a strategic improvisation where structured business knowledge provides the foundation for spontaneous creative breakthroughs"
            elif concept2.lower() == 'symphony':
                return f"a strategic composition where different departments harmonize their efforts to create business results greater than individual contributions"
            elif concept2.lower() == 'rhythm':
                return f"a strategic beat that coordinates different business elements in precise timing to achieve smooth, predictable outcomes"
            elif concept2.lower() == 'orchestra':
                return f"a strategic ensemble where individual business talents combine under unified direction to create complex, harmonious outcomes"
            elif concept2.lower() == 'piano':
                return f"a strategic instrument capable of both delicate touches and powerful chords, adapting its expression to match business requirements"
            else:
                return f"a strategic composition that blends {user_concept_clean} with the {self._get_music_quality(concept2)} patterns of {domain_concept_clean}"
        
        elif domain == 'sports':
            if concept2.lower() == 'chess':
                return f"a strategic game where each business move is calculated several steps ahead, positioning for long-term competitive advantage"
            elif concept2.lower() == 'basketball':
                return f"a strategic team sport that requires individual excellence and group coordination to score consistently against opposing forces"
            elif concept2.lower() == 'marathon':
                return f"a strategic endurance challenge that requires steady pacing, resource management, and mental resilience over the long haul"
            elif concept2.lower() == 'soccer':
                return f"a strategic flow game that requires seamless coordination between different business positions to create scoring opportunities"
            elif concept2.lower() == 'tennis':
                return f"a strategic individual performance that demands split-second decision making and adaptation to opponent's business tactics"
            else:
                return f"a strategic competition that combines {user_concept_clean} with the {self._get_sports_quality(concept2)} dynamics of {domain_concept_clean}"
        
        elif domain == 'business':
            return f"a strategic hybrid that merges {user_concept_clean} capabilities with the {self._get_business_quality(concept2)} approach of {domain_concept_clean}"
        
        else:
            # Create better fallback analogies for unknown concepts
            return self._generate_creative_hybrid_analogy(user_concept_clean, domain_concept_clean)
    
    def _get_nature_quality(self, concept: str) -> str:
        """Get characteristic quality for nature concepts."""
        qualities = {
            'forest': 'interconnected growth', 'ocean': 'vast depth', 'mountain': 'stable strength',
            'river': 'flowing adaptation', 'desert': 'survival resilience', 'volcano': 'transformative power'
        }
        return qualities.get(concept.lower(), 'adaptive')
    
    def _get_tech_quality(self, concept: str) -> str:
        """Get characteristic quality for technology concepts.""" 
        qualities = {
            'computer': 'processing', 'smartphone': 'connectivity', 'internet': 'networking',
            'robot': 'automation', 'AI': 'intelligence', 'satellite': 'communication'
        }
        return qualities.get(concept.lower(), 'digital')
    
    def _get_animal_quality(self, concept: str) -> str:
        """Get characteristic quality for animal concepts."""
        qualities = {
            'lion': 'leadership', 'wolf': 'pack coordination', 'eagle': 'precision targeting',
            'ant': 'collective organization', 'dolphin': 'social intelligence', 'bee': 'collaborative'
        }
        return qualities.get(concept.lower(), 'survival')
    
    def _get_music_quality(self, concept: str) -> str:
        """Get characteristic quality for music concepts."""
        qualities = {
            'jazz': 'improvisational', 'symphony': 'orchestrated', 'rhythm': 'coordinating',
            'harmony': 'balancing', 'melody': 'flowing', 'composition': 'structured'
        }
        return qualities.get(concept.lower(), 'harmonic')
    
    def _get_architecture_quality(self, concept: str) -> str:
        """Get characteristic quality for architecture concepts."""
        qualities = {
            'bridge': 'connecting', 'tower': 'elevating', 'foundation': 'supporting',
            'arch': 'load-bearing', 'dome': 'encompassing', 'tunnel': 'passage-creating'
        }
        return qualities.get(concept.lower(), 'structural')
    
    def _get_business_quality(self, concept: str) -> str:
        """Get characteristic quality for business concepts."""
        qualities = {
            'market': 'competitive', 'strategy': 'planning', 'leadership': 'guiding',
            'innovation': 'creative', 'partnership': 'collaborative', 'investment': 'growth-focused'
        }
        return qualities.get(concept.lower(), 'strategic')
    
    def _get_sports_quality(self, concept: str) -> str:
        """Get characteristic quality for sports concepts."""
        qualities = {
            'basketball': 'team coordination', 'chess': 'strategic thinking', 'marathon': 'endurance',
            'swimming': 'flow efficiency', 'climbing': 'problem-solving', 'cycling': 'momentum-building'
        }
        return qualities.get(concept.lower(), 'competitive')
    
    def _create_cross_domain_analogy(self, source_concept: str, target_concept: str, strength: float) -> str:
        """Create analogies between concepts from different domains."""
        
        if strength > 0.85:
            return f"both operate through sophisticated systems that coordinate multiple elements to achieve complex outcomes that seem almost effortless"
        elif strength > 0.8:
            return f"both rely on precise timing and coordination between different components to create powerful, unified results"
        elif strength > 0.75:
            return f"both build complexity from simple principles, creating emergent properties that exceed the sum of their parts"
        elif strength > 0.7:
            return f"both demonstrate how individual elements can combine to create collective intelligence and adaptive responses"
        elif strength > 0.65:
            return f"both show how structure and flexibility must balance to create systems that are both stable and responsive"
        elif strength > 0.6:
            return f"both exhibit patterns of growth and adaptation that allow them to thrive in changing environments"
        else:
            return f"both reveal unexpected structural similarities in how they organize and channel energy toward their purposes"
    
    def _interpret_blend(self, blend: str, domain: str):
        """Provide creative interpretation of a blend."""
        interpretations = {
            'nature': "Could inspire eco-friendly applications or biomimetic designs",
            'technology': "Might lead to innovative digital solutions or automated systems", 
            'animals': "Could suggest new behavioral models or biological approaches",
            'music': "Might inspire rhythmic or harmonious approaches to the problem",
            'architecture': "Could suggest structural or foundational design principles",
            'sports': "Might inspire competitive strategies or performance optimization",
            'business': "Could lead to new market opportunities or strategic approaches"
        }
        
        interpretation = interpretations.get(domain, "Represents an interesting new perspective worth exploring")
        print(f"     {interpretation}")
    
    def ask_for_another_round(self) -> bool:
        """Ask if user wants to explore another concept."""
        print("\n" + "=" * 60)
        print("🔄 EXPLORE ANOTHER CONCEPT?")
        print("-" * 30)
        
        response = input("Would you like to explore analogies for a different concept? (y/n): ").strip().lower()
        return response in ['y', 'yes']
    
    def choose_mode(self) -> str:
        """Let user choose between single concept analysis or two-concept comparison."""
        print("🎯 WHAT WOULD YOU LIKE TO DO?")
        print("-" * 30)
        print("1. Explore analogies for one concept")
        print("2. Compare two concepts and find their connection")
        print()
        
        while True:
            choice = input("Enter your choice (1 or 2): ").strip()
            if choice in ['1', '2']:
                return choice
            print("Please enter 1 or 2")
    
    def get_two_concepts(self) -> tuple:
        """Get two concepts from the user for comparison."""
        print("🔗 CONCEPT COMPARISON")
        print("-" * 30)
        print("I'll help you understand how two concepts connect and create analogies between them.")
        print()
        
        while True:
            concept1 = input("First concept: ").strip()
            if not concept1:
                print("Please enter the first concept!")
                continue
            if len(concept1.split()) > 4:
                print("Keep it concise - a few words at most")
                continue
            break
            
        while True:
            concept2 = input("Second concept: ").strip()
            if not concept2:
                print("Please enter the second concept!")
                continue
            if len(concept2.split()) > 4:
                print("Keep it concise - a few words at most")
                continue
            break
            
        return concept1.lower().replace(" ", "_"), concept2.lower().replace(" ", "_")
    
    def analyze_two_concepts(self, concept1: str, concept2: str):
        """Analyze the relationship between two concepts."""
        print(f"\n🔬 ANALYZING CONNECTION BETWEEN '{concept1.replace('_', ' ').title()}' AND '{concept2.replace('_', ' ').title()}'...")
        print("-" * 60)
        
        try:
            # Get embeddings for both concepts
            embeddings = self.system.embedding_provider.embed_texts([concept1, concept2])
            embedding1, embedding2 = embeddings[0], embeddings[1]
            
            # Analyze concept characteristics using embedding similarity to reference concepts
            char1 = self._analyze_concept_characteristics(concept1, embedding1)
            char2 = self._analyze_concept_characteristics(concept2, embedding2)
            
            # Create NoveltyItem objects
            from surprise_topology import NoveltyItem
            item1 = NoveltyItem(content=concept1, embedding=embedding1)
            item2 = NoveltyItem(content=concept2, embedding=embedding2)
            
            # Calculate similarity/surprise distance
            surprise_distance = self.system.surprise_calc.surprise_distance(item1, item2)
            similarity = 1 - surprise_distance  # Convert to similarity score
            
            print(f"📊 CONNECTION STRENGTH: {similarity:.3f}")
            if similarity > 0.8:
                print("🔥 Very Strong Connection!")
            elif similarity > 0.6:
                print("⚡ Strong Connection!")
            elif similarity > 0.4:
                print("🤝 Moderate Connection")
            elif similarity > 0.2:
                print("🔍 Subtle Connection")
            else:
                print("🌟 Surprising/Novel Connection!")
            
            print()
            
            # Identify domains using embedding-based analysis
            domain1 = char1.get('domain', 'unknown')
            domain2 = char2.get('domain', 'unknown')
            
            print("🎯 ANALOGICAL CONNECTIONS:")
            print("-" * 40)
            
            # Create multiple types of analogies using concept characteristics
            self._create_direct_analogy(concept1, concept2, similarity, char1, char2)
            self._create_structural_analogy(concept1, concept2, domain1, domain2, similarity, char1, char2)
            self._create_functional_analogy(concept1, concept2, similarity, char1, char2)
            
            print("\n💡 POTENTIAL HYBRID CONCEPT:")
            print("-" * 40)
            # Use domain2 for hybrid analogy since that's usually the more concrete concept
            hybrid_analogy = self._create_domain_aware_hybrid_analogy(concept1, concept2, char1, char2)
            concept1_clean = concept1.replace('_', ' ').title()
            concept2_clean = concept2.replace('_', ' ').title()
            print(f"🔬 **{concept1_clean} + {concept2_clean}** could be like {hybrid_analogy}")
            
        except Exception as e:
            print(f"❌ Error analyzing concepts: {str(e)}")
    
    def _create_direct_analogy(self, concept1: str, concept2: str, similarity: float, char1: dict, char2: dict):
        """Create direct analogical comparison using concept characteristics."""
        c1_clean = concept1.replace('_', ' ')
        c2_clean = concept2.replace('_', ' ')
        
        # Create analogies based on actual concept characteristics
        analogy = self._generate_characteristic_based_analogy(c1_clean, c2_clean, similarity, char1, char2)
        
        print(f"1. **{c1_clean.title()}** is like **{c2_clean.title()}**: {analogy}")
    
    def _create_structural_analogy(self, concept1: str, concept2: str, domain1: str, domain2: str, similarity: float, char1: dict, char2: dict):
        """Create structural analogy based on domains and characteristics."""
        c1_clean = concept1.replace('_', ' ')
        c2_clean = concept2.replace('_', ' ')
        
        # Create meaningful structural analogies using characteristics
        if not char1 or not char2:
            analogy = f"both {c1_clean} and {c2_clean} represent distinct approaches to organizing and structuring their respective domains"
        else:
            chars1 = char1.get('characteristics', {})
            chars2 = char2.get('characteristics', {})
            domain1 = char1.get('domain', 'unknown')
            domain2 = char2.get('domain', 'unknown')
            
            # Find meaningful structural patterns
            structural_chars1 = [c for c in chars1.keys() if c in ['building', 'connecting', 'organizing', 'structuring', 'processing', 'transport']]
            structural_chars2 = [c for c in chars2.keys() if c in ['building', 'connecting', 'organizing', 'structuring', 'processing', 'transport']]
            
            if structural_chars1 and structural_chars2:
                char1_struct = structural_chars1[0]
                char2_struct = structural_chars2[0]
                analogy = f"both {c1_clean} and {c2_clean} demonstrate {char1_struct} and {char2_struct} organizational approaches - showing how different domains solve structural challenges through specialized methods"
            else:
                # Create structural analogies based on discovered characteristics
                chars1_list = list(chars1.keys())[:2] 
                chars2_list = list(chars2.keys())[:2]
                
                if chars1_list and chars2_list:
                    char1_primary = chars1_list[0]
                    char2_primary = chars2_list[0]
                    
                    # Create structural analogy based on discovered characteristics
                    analogy = f"both {c1_clean} and {c2_clean} share structural parallels - {c1_clean} operates through {char1_primary} organization while {c2_clean} functions via {char2_primary} arrangement"
                else:
                    analogy = f"both {c1_clean} and {c2_clean} represent different approaches to structuring reality in their respective domains"
        
        print(f"2. **{c1_clean.title()}** and **{c2_clean.title()}**: {analogy}")
    
    def _create_functional_analogy(self, concept1: str, concept2: str, similarity: float, char1: dict, char2: dict):
        """Create functional analogy based on what they do."""
        c1_clean = concept1.replace('_', ' ')
        c2_clean = concept2.replace('_', ' ')
        
        # Create functional analogies based on characteristics
        analogy = self._generate_functional_analogy_with_characteristics(c1_clean, c2_clean, similarity, char1, char2)
        
        print(f"3. **{c1_clean.title()}** and **{c2_clean.title()}**: {analogy}")
    
    def _analyze_concept_characteristics(self, concept: str, embedding):
        """Dynamically discover concept characteristics using embedding space exploration."""
        
        # Use more specific and comprehensive probe concepts
        probe_concepts = [
            # Speed & Movement
            'fast', 'slow', 'quick', 'rapid', 'speedy', 'swift', 'sluggish', 'motionless',
            
            # Size & Scale  
            'large', 'small', 'huge', 'tiny', 'massive', 'miniature', 'enormous', 'microscopic',
            
            # Behavior & Action (more specific)
            'aggressive', 'peaceful', 'stealthy', 'loud', 'hidden', 'visible', 'predatory', 'harmless',
            'social', 'solitary', 'cooperative', 'competitive', 'hunting', 'growing', 'flowering',
            
            # Physical Properties
            'strong', 'weak', 'powerful', 'fragile', 'hard', 'soft', 'flexible', 'rigid', 'smooth', 'rough',
            
            # Human Activities & Qualities  
            'creative', 'analytical', 'artistic', 'scientific', 'criminal', 'honest', 'deceptive',
            'intelligent', 'cunning', 'wise', 'foolish', 'skilled', 'clumsy', 'legal', 'illegal',
            
            # Domain Categories (more specific) - added more anatomical/body concepts
            'natural', 'artificial', 'biological', 'mechanical', 'electronic', 'organic', 'synthetic',
            'animal', 'plant', 'human', 'machine', 'mineral', 'living', 'non-living',
            'anatomical', 'bodily', 'physical', 'sensory', 'locomotive', 'appendage',
            
            # Functions & Purposes - added more body-related functions
            'protective', 'destructive', 'nourishing', 'toxic', 'healing', 'harmful', 
            'transport', 'communication', 'processing', 'building', 'breaking', 'connecting',
            'growing', 'reproducing', 'photosynthesis', 'breathing', 'eating', 'sleeping',
            'walking', 'balancing', 'gripping', 'supporting', 'tactile', 'manipulating',
            
            # Economic & Social
            'expensive', 'cheap', 'valuable', 'worthless', 'traded', 'manufactured', 'cultivated',
            'regulated', 'taxed', 'profitable', 'commercial', 'industrial', 'agricultural'
        ]
        
        # Get embeddings for all probe concepts
        probe_embeddings = self.system.embedding_provider.embed_texts(probe_concepts)
        
        # Calculate similarities
        similarities = {}
        concept_embedding = embedding
        
        for probe_concept, probe_embedding in zip(probe_concepts, probe_embeddings):
            from surprise_topology import NoveltyItem
            concept_item = NoveltyItem(content=concept, embedding=concept_embedding)
            probe_item = NoveltyItem(content=probe_concept, embedding=probe_embedding)
            distance = self.system.surprise_calc.surprise_distance(concept_item, probe_item)
            similarities[probe_concept] = 1 - distance  # Convert to similarity
        
        # Trust the embedding similarities - NO FILTERING
        # The embeddings may capture unexpected but valid associations
        sorted_similarities = sorted(similarities.items(), key=lambda x: x[1], reverse=True)
        top_characteristics = dict(sorted_similarities[:5])
        
        # Determine domain more intelligently by looking for domain-related characteristics
        # Prioritize actual domain categories over descriptive adjectives
        domain_categories = ['biological', 'anatomical', 'bodily', 'human', 'animal', 'plant', 'mechanical', 
                           'electronic', 'artificial', 'natural', 'machine', 'organic', 'synthetic', 'mineral']
        
        # Look for highest-scoring domain category first
        primary_domain = 'unknown'
        domain_score = 0
        
        for char, score in sorted_similarities[:10]:  # Check top 10 characteristics
            if char in domain_categories and score > domain_score:
                primary_domain = char
                domain_score = score
        
        # If no domain category found, use the highest scoring characteristic
        if primary_domain == 'unknown' and top_characteristics:
            top_chars_list = list(top_characteristics.keys())
            primary_domain = top_chars_list[0]
            domain_score = top_characteristics.get(primary_domain, 0)
        
        return {
            'domain': primary_domain,
            'characteristics': top_characteristics,
            'domain_score': domain_score,
            'all_similarities': similarities  # Keep full data for debugging
        }
    
    def _generate_characteristic_based_analogy(self, concept1: str, concept2: str, similarity: float, char1: dict, char2: dict) -> str:
        """Generate specific analogies based on discovered characteristics, not templates."""
        
        if not char1 or not char2:
            return f"Both {concept1} and {concept2} operate through distinct mechanisms"
        
        chars1 = char1.get('characteristics', {})
        chars2 = char2.get('characteristics', {})
        
        if not chars1 or not chars2:
            return f"Both {concept1} and {concept2} serve specialized functions"
        
        # Get actual characteristics discovered by embeddings
        char1_items = list(chars1.items())[:3]  # (characteristic, score) pairs
        char2_items = list(chars2.items())[:3]
        
        # Look for shared characteristics
        shared_chars = []
        for char1_name, char1_score in char1_items:
            for char2_name, char2_score in char2_items:
                if char1_name == char2_name:
                    shared_chars.append((char1_name, (char1_score + char2_score) / 2))
        
        if shared_chars:
            # Focus on the strongest shared characteristic
            shared_chars.sort(key=lambda x: x[1], reverse=True)
            shared_char = shared_chars[0][0]
            
            # Create analogy based on the shared characteristic discovered by embeddings
            return f"Both {concept1} and {concept2} demonstrate {shared_char} qualities, revealing an unexpected connection through this common characteristic"
        
        # If no shared characteristics, create contrast-based analogy
        primary1 = char1_items[0][0] if char1_items else 'specialized'
        primary2 = char2_items[0][0] if char2_items else 'unique'
        
        # Create specific analogies based on the actual discovered characteristics
        return f"{concept1.title()} embodies {primary1} functionality while {concept2} represents {primary2} craftsmanship - both excel through specialized adaptation to their specific purposes"
    
    def _generate_functional_analogy_with_characteristics(self, concept1: str, concept2: str, similarity: float, char1: dict, char2: dict) -> str:
        """Generate functional analogies using embedding-discovered characteristics."""
        
        if not char1 or not char2:
            return f"Both {concept1} and {concept2} serve distinct functional purposes discovered through embedding analysis"
        
        chars1 = char1.get('characteristics', {})
        chars2 = char2.get('characteristics', {})
        
        if not chars1 or not chars2:
            return f"Both {concept1} and {concept2} fulfill unique roles within their embedding-discovered contexts"
        
        # Find shared characteristics with high scores
        shared_characteristics = []
        for char in chars1:
            if char in chars2:
                avg_score = (chars1[char] + chars2[char]) / 2
                if avg_score > 0.4:  # Threshold for meaningful shared characteristics
                    shared_characteristics.append((char, avg_score))
        
        # Sort by strength
        shared_characteristics.sort(key=lambda x: x[1], reverse=True)
        
        # Get top characteristics for each concept
        top_chars1 = sorted(chars1.items(), key=lambda x: x[1], reverse=True)[:2]
        top_chars2 = sorted(chars2.items(), key=lambda x: x[1], reverse=True)[:2]
        
        if shared_characteristics:
            # Emphasize shared functional characteristics
            primary_shared = shared_characteristics[0][0]
            if len(shared_characteristics) > 1:
                secondary_shared = shared_characteristics[1][0]
                return f"Both {concept1} and {concept2} demonstrate {primary_shared} qualities and {secondary_shared} characteristics, suggesting they fulfill similar functional roles through different manifestations"
            else:
                distinctive1 = top_chars1[0][0] if top_chars1[0][0] != primary_shared else (top_chars1[1][0] if len(top_chars1) > 1 else "specialized")
                distinctive2 = top_chars2[0][0] if top_chars2[0][0] != primary_shared else (top_chars2[1][0] if len(top_chars2) > 1 else "unique")
                return f"Both {concept1} and {concept2} share {primary_shared} functionality, though {concept1} emphasizes {distinctive1} aspects while {concept2} highlights {distinctive2} features"
        else:
            # Emphasize contrasting but complementary functions
            primary1 = top_chars1[0][0] if top_chars1 else "distinct"
            primary2 = top_chars2[0][0] if top_chars2 else "specialized"
            return f"While {concept1} operates through {primary1} mechanisms and {concept2} functions via {primary2} processes, each represents a distinct approach to solving problems in their domain"
    
    def _generate_functional_analogy_for_concepts(self, concept1: str, concept2: str, similarity: float) -> str:
        """Generate functional analogies that reveal how concepts accomplish their purposes."""
        
        # Focus on functional patterns that highlight what each concept does
        if similarity > 0.5:
            return f"both {concept1} and {concept2} achieve their purposes through optimization - each represents a refined solution that maximizes effectiveness within its operational constraints"
        elif similarity > 0.3:
            return f"both {concept1} and {concept2} demonstrate functional specialization - where specific designs enable specific capabilities, showing how purpose shapes form"
        else:
            return f"both {concept1} and {concept2} solve different problems using contrasting functional philosophies - {concept1} and {concept2} represent alternative paradigms for achieving desired outcomes"
    
    def _generate_concept_specific_analogy(self, concept1: str, concept2: str, similarity: float) -> str:
        """Generate meaningful analogies that work for any concepts but reveal specific insights."""
        
        # Create analogies that highlight universal patterns while being specific to the concept pair
        if similarity > 0.7:
            return f"both {concept1} and {concept2} operate as sophisticated systems where multiple components work together - showing how high similarity often reflects shared organizational principles"
        elif similarity > 0.6:
            return f"both {concept1} and {concept2} demonstrate specialized efficiency - each has evolved optimal approaches within their respective domains"
        elif similarity > 0.5:
            return f"both {concept1} and {concept2} balance structure with adaptability - maintaining core functionality while responding to changing conditions"
        elif similarity > 0.4:
            return f"both {concept1} and {concept2} represent engineered solutions - where form and function have been shaped by specific requirements and constraints"
        elif similarity > 0.3:
            return f"both {concept1} and {concept2} bridge different domains - revealing how seemingly separate fields can share fundamental operational patterns"
        elif similarity > 0.2:
            return f"both {concept1} and {concept2} solve problems through distinct methodologies - illustrating how diversity of approach can address similar underlying challenges"
        else:
            return f"both {concept1} and {concept2} represent polar opposites that paradoxically illuminate each other - their extreme differences reveal the full spectrum of possibilities between them"
    
    def _generate_structural_analogy_for_unknown_concepts(self, concept1: str, concept2: str) -> str:
        """Generate structural analogies for concepts not in known domains using general principles."""
        
        # Create structural analogies that reveal architectural/organizational patterns
        return f"both {concept1} and {concept2} exhibit structural intelligence - where {concept1} represents one approach to organizing components, while {concept2} demonstrates an alternative organizational strategy, together showing the spectrum of possible structural solutions"
    
    def _create_domain_aware_hybrid_analogy(self, concept1: str, concept2: str, char1: dict, char2: dict) -> str:
        """Generate domain-aware hybrid analogies that make sense."""
        
        if not char1 or not char2:
            return "an innovative concept that bridges different domains of knowledge"
        
        domain1 = char1.get('domain', 'unknown')
        domain2 = char2.get('domain', 'unknown') 
        chars1 = char1.get('characteristics', {})
        chars2 = char2.get('characteristics', {})
        
        if not chars1 or not chars2:
            return f"a cross-disciplinary approach that combines insights from {domain1} and {domain2} domains"
        
        top_char1 = list(chars1.keys())[0]
        top_char2 = list(chars2.keys())[0]
        
        # Create sensible hybrid concepts based on domain combinations
        if domain1 == 'biological' and domain2 == 'artistic':
            return f"bio-inspired art that uses {top_char1} natural patterns to create {top_char2} visual compositions - like paintings that mimic the branching patterns and flow dynamics found in plant systems"
        elif domain1 == 'artistic' and domain2 == 'biological':
            return f"bio-mimetic design that applies {top_char1} artistic principles to understand {top_char2} biological systems - such as using compositional techniques to visualize and study natural processes"
        elif domain1 == 'person' and domain2 == 'biological':
            return f"educational approaches that use {concept1}'s {top_char1} methods to teach about {concept2}'s {top_char2} functions - making biological concepts more accessible through creative presentation"
        elif domain1 == 'biological' and domain2 == 'person':
            return f"biomimetic innovations inspired by {concept1}'s {top_char1} mechanisms to enhance human {top_char2} capabilities"
        elif domain1 == domain2:
            return f"a synthesis within the {domain1} domain that combines {concept1}'s {top_char1} aspects with {concept2}'s {top_char2} elements"
        else:
            return f"a hybrid concept combining {concept1}'s {top_char1} qualities with {concept2}'s {top_char2} characteristics"
    
    def _generate_creative_hybrid_analogy(self, concept1: str, concept2: str) -> str:
        """Generate creative hybrid analogies that envision meaningful combinations."""
        
        # Create hybrid concepts that suggest plausible innovations
        return f"a hybrid innovation where the principles of {concept1} are applied to enhance {concept2}, or vice versa - potentially creating a solution that combines {concept1}'s strengths with {concept2}'s capabilities to solve problems that neither could address independently"
    
    def run(self):
        """Run the interactive analogy maker."""
        self.welcome_user()
        
        while True:
            try:
                # Choose mode
                mode = self.choose_mode()
                
                if mode == '1':
                    # Single concept analysis
                    user_concept = self.get_user_concept()
                    context_concepts = self.get_additional_context()
                    selected_domains = self.choose_analogy_domains()
                    
                    # Analyze and present results
                    analysis = self.analyze_concept(user_concept, context_concepts, selected_domains)
                    self.present_findings(analysis)
                    self.offer_hybrid_concepts(analysis)
                    
                elif mode == '2':
                    # Two concept comparison
                    concept1, concept2 = self.get_two_concepts()
                    self.analyze_two_concepts(concept1, concept2)
                
                # Ask if they want to continue
                if not self.ask_for_another_round():
                    break
                    
                # Reset the system for next round
                self.system = SurpriseTopologySystem(provider)
                print("\n" + "🔄 Starting fresh analysis...\n")
                
            except KeyboardInterrupt:
                print("\n\n👋 Thanks for using the Analogy Maker!")
                break
            except Exception as e:
                print(f"\n❌ Oops! Something went wrong: {e}")
                print("Let's try again...\n")
        
        print("\n🎓 Remember: The best analogies help us see familiar things in new ways!")
        print("Keep exploring connections - that's where innovation happens! ✨")

def main():
    """Run the interactive analogy maker."""
    maker = AnalogyMaker()
    maker.run()

if __name__ == "__main__":
    main()