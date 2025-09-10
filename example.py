#!/usr/bin/env python3
"""
Example usage of the Analogy Maker tool.

This script demonstrates how to use the interactive analogy maker
to discover connections between different concepts.
"""

from interactive_analogy_maker import AnalogyMaker

def main():
    """Run example analogy analyses."""
    
    print("🔗 Analogy Maker - Example Usage")
    print("=" * 50)
    
    # Create the analogy maker
    tool = AnalogyMaker()
    
    # Example 1: Technology and Nature
    print("\n📡 EXAMPLE 1: Technology meets Nature")
    print("-" * 40)
    tool.analyze_two_concepts("telescope", "poetry")
    
    # Example 2: Creative disciplines
    print("\n🎨 EXAMPLE 2: Creative Disciplines")
    print("-" * 40) 
    tool.analyze_two_concepts("origami", "computer_programming")
    
    # Example 3: Scientific concepts
    print("\n🔬 EXAMPLE 3: Scientific Exploration")
    print("-" * 40)
    tool.analyze_two_concepts("quantum_entanglement", "jazz_improvisation")
    
    # Example 4: Everyday concepts
    print("\n🍳 EXAMPLE 4: Learning and Development")
    print("-" * 40)
    tool.analyze_two_concepts("machine_learning", "cooking")
    
    print("\n✨ Try your own concept pairs!")
    print("   tool.analyze_two_concepts('your_concept1', 'your_concept2')")

if __name__ == "__main__":
    main()