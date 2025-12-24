"""
Main Application for Lokesh.ai

This is the main application that integrates all components:
- FOL Processing
- Natural Language Processing
- Propositional Logic
- JSON Configuration
- Web API Interface
"""

import json
import logging
from typing import Dict, List, Any, Optional
from dataclasses import dataclass, asdict
from datetime import datetime
import traceback
import os
import sys

# Add the src directory to the path for imports
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'python'))

from fol_processor import FOLParser, KnowledgeBase, Formula, Unification, Resolution
from nlp_processor import NLPProcessor, AnalysisResult
from propositional_logic import (
    PropositionalParser, TruthTableGenerator, LogicalEquivalence,
    NormalFormConverter, PropositionalInference
)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

@dataclass
class ProcessingRequest:
    """Represents a processing request"""
    query: str
    logic_type: str
    config: Dict[str, Any] = None
    timestamp: str = None
    
    def __post_init__(self):
        if self.timestamp is None:
            self.timestamp = datetime.now().isoformat()
        if self.config is None:
            self.config = {}

@dataclass
class ProcessingResult:
    """Represents a processing result"""
    request: ProcessingRequest
    success: bool
    result: Any = None
    error: str = None
    processing_time: float = 0.0
    metadata: Dict[str, Any] = None
    
    def __post_init__(self):
        if self.metadata is None:
            self.metadata = {}

class LokeshAI:
    """Main Lokesh.ai Application Class"""
    
    def __init__(self, config_path: str = None):
        """Initialize the Lokesh.ai application"""
        logger.info("Initializing Lokesh.ai...")
        
        # Load configuration
        self.config = self._load_config(config_path)
        
        # Initialize components
        self.fol_parser = FOLParser()
        self.knowledge_base = KnowledgeBase()
        self.nlp_processor = NLPProcessor()
        self.prop_parser = PropositionalParser()
        self.tt_generator = TruthTableGenerator()
        self.equivalence_checker = LogicalEquivalence()
        self.nf_converter = NormalFormConverter()
        self.inference_engine = PropositionalInference()
        
        # Load initial knowledge base
        self._load_knowledge_base()
        
        # Processing history
        self.processing_history: List[ProcessingResult] = []
        
        logger.info("Lokesh.ai initialized successfully")
    
    def _load_config(self, config_path: str = None) -> Dict[str, Any]:
        """Load configuration from file or use defaults"""
        default_config = {
            "name": "Lokesh.ai",
            "version": "1.0.0",
            "settings": {
                "defaultLogicType": "fol",
                "maxProcessingTime": 30,
                "enableCache": True,
                "logLevel": "info"
            },
            "database": {
                "type": "json",
                "path": "data/database.json"
            }
        }
        
        if config_path and os.path.exists(config_path):
            try:
                with open(config_path, 'r') as f:
                    config = json.load(f)
                logger.info(f"Configuration loaded from {config_path}")
                return config
            except Exception as e:
                logger.error(f"Error loading config: {e}")
                return default_config
        else:
            logger.info("Using default configuration")
            return default_config
    
    def _load_knowledge_base(self):
        """Load initial knowledge base"""
        try:
            db_path = self.config.get("database", {}).get("path", "data/database.json")
            if os.path.exists(db_path):
                with open(db_path, 'r') as f:
                    db_data = json.load(f)
                
                # Load facts and rules
                for fact_str in db_data.get("knowledge_base", {}).get("facts", []):
                    try:
                        if isinstance(fact_str, dict):
                            fact_str = fact_str.get("text", str(fact_str))
                        self.knowledge_base.add_fact_from_string(str(fact_str))
                    except Exception as e:
                        logger.warning(f"Error loading fact {fact_str}: {e}")
                
                for rule_str in db_data.get("knowledge_base", {}).get("rules", []):
                    try:
                        if isinstance(rule_str, dict):
                            rule_str = rule_str.get("text", str(rule_str))
                        self.knowledge_base.add_rule_from_string(str(rule_str))
                    except Exception as e:
                        logger.warning(f"Error loading rule {rule_str}: {e}")
                
                logger.info(f"Knowledge base loaded: {len(self.knowledge_base.facts)} facts, {len(self.knowledge_base.rules)} rules")
        except Exception as e:
            logger.error(f"Error loading knowledge base: {e}")
    
    def process_request(self, request: ProcessingRequest) -> ProcessingResult:
        """Process a request and return results"""
        start_time = datetime.now()
        
        try:
            logger.info(f"Processing request: {request.query} (type: {request.logic_type})")
            
            # Route to appropriate processor
            if request.logic_type.lower() == "fol":
                result = self._process_fol(request)
            elif request.logic_type.lower() == "propositional":
                result = self._process_propositional(request)
            elif request.logic_type.lower() == "natural":
                result = self._process_natural(request)
            else:
                raise ValueError(f"Unknown logic type: {request.logic_type}")
            
            # Calculate processing time
            end_time = datetime.now()
            processing_time = (end_time - start_time).total_seconds()
            
            # Create result
            processing_result = ProcessingResult(
                request=request,
                success=True,
                result=result,
                processing_time=processing_time,
                metadata={
                    "processor": request.logic_type,
                    "timestamp": end_time.isoformat()
                }
            )
            
            # Add to history
            self.processing_history.append(processing_result)
            
            logger.info(f"Request processed successfully in {processing_time:.2f}s")
            return processing_result
            
        except Exception as e:
            # Calculate processing time
            end_time = datetime.now()
            processing_time = (end_time - start_time).total_seconds()
            
            error_msg = f"Error processing request: {str(e)}"
            logger.error(error_msg)
            logger.error(traceback.format_exc())
            
            # Create error result
            processing_result = ProcessingResult(
                request=request,
                success=False,
                error=error_msg,
                processing_time=processing_time,
                metadata={
                    "error_type": type(e).__name__,
                    "timestamp": end_time.isoformat()
                }
            )
            
            # Add to history
            self.processing_history.append(processing_result)
            
            return processing_result
    
    def _process_fol(self, request: ProcessingRequest) -> Dict[str, Any]:
        """Process First-Order Logic request"""
        # Parse the query
        formula = self.fol_parser.parse(request.query)
        
        # Query the knowledge base
        kb_result = self.knowledge_base.query(request.query)
        
        # Perform additional analysis
        variables = formula.get_variables()
        predicates = formula.predicates
        
        # Generate explanation
        explanation = self._generate_fol_explanation(formula, kb_result)
        
        return {
            "type": "fol",
            "parsed_formula": str(formula),
            "variables": list(variables),
            "predicates": [{"name": p.name, "arity": len(p.arguments), "negated": p.negated} for p in predicates],
            "knowledge_base_result": kb_result,
            "explanation": explanation,
            "logic_representation": {
                "quantifiers": [{"type": q.value, "variable": v} for q, v in formula.quantifiers],
                "structure": self._analyze_formula_structure(formula)
            }
        }
    
    def _process_propositional(self, request: ProcessingRequest) -> Dict[str, Any]:
        """Process Propositional Logic request"""
        # Parse the expression
        expression = self.prop_parser.parse(request.query)
        
        # Generate truth table
        truth_table = self.tt_generator.generate_truth_table(expression)
        
        # Check for normal forms
        cnf = self.nf_converter.to_cnf(expression)
        dnf = self.nf_converter.to_dnf(expression)
        
        # Test common inference rules
        inference_results = {}
        if expression.operator == LogicalOperator.IMPLIES:
            # Try modus ponens if we have relevant facts
            for fact in self.knowledge_base.facts:
                if fact.predicates and len(fact.predicates) == 1:
                    fact_str = str(fact.predicates[0])
                    try:
                        fact_expr = self.prop_parser.parse(fact_str)
                        mp_result = self.inference_engine.modus_ponens(fact_str, request.query)
                        if mp_result.get("valid"):
                            inference_results["modus_ponens"] = mp_result
                    except:
                        pass
        
        return {
            "type": "propositional",
            "parsed_expression": str(expression),
            "truth_table": truth_table,
            "normal_forms": {
                "cnf": str(cnf),
                "dnf": str(dnf)
            },
            "inference_results": inference_results,
            "analysis": {
                "proposition_count": len(expression.get_propositions()),
                "complexity": self._calculate_complexity(expression),
                "is_well_formed": True
            }
        }
    
    def _process_natural(self, request: ProcessingRequest) -> Dict[str, Any]:
        """Process Natural Language request"""
        # Perform NLP analysis
        nlp_result = self.nlp_processor.process(request.query)
        
        # Try to convert to logical form if possible
        logical_form = self._extract_logical_form(nlp_result)
        
        # Generate response
        response = self._generate_natural_response(nlp_result, logical_form)
        
        return {
            "type": "natural",
            "nlp_analysis": {
                "sentiment": nlp_result.sentiment.value,
                "intent": nlp_result.intent.value,
                "confidence": nlp_result.confidence,
                "entities": [
                    {
                        "text": entity.text,
                        "type": entity.entity_type.value,
                        "confidence": entity.confidence
                    }
                    for entity in nlp_result.entities
                ],
                "keywords": nlp_result.keywords
            },
            "logical_form": logical_form,
            "response": response,
            "metadata": nlp_result.metadata
        }
    
    def _generate_fol_explanation(self, formula: Formula, kb_result: Dict[str, Any]) -> str:
        """Generate explanation for FOL formula"""
        explanation = f"First-Order Logic Analysis:\n\n"
        explanation += f"Formula: {formula}\n\n"
        
        if formula.quantifiers:
            explanation += f"Quantifiers: {len(formula.quantifiers)}\n"
            for quantifier, var in formula.quantifiers:
                explanation += f"  - {quantifier.value}{var}\n"
        
        explanation += f"\nPredicates: {len(formula.predicates)}\n"
        for pred in formula.predicates:
            explanation += f"  - {pred.name} (arity: {len(pred.arguments)})\n"
        
        variables = formula.get_variables()
        if variables:
            explanation += f"\nVariables: {', '.join(variables)}\n"
        
        if kb_result.get("success"):
            explanation += f"\nKnowledge Base: Found {kb_result['count']} matching facts\n"
        else:
            explanation += "\nKnowledge Base: No matching facts found\n"
        
        return explanation
    
    def _analyze_formula_structure(self, formula: Formula) -> Dict[str, Any]:
        """Analyze the structure of a formula"""
        return {
            "has_quantifiers": len(formula.quantifiers) > 0,
            "quantifier_count": len(formula.quantifiers),
            "predicate_count": len(formula.predicates),
            "has_operator": formula.operator is not None,
            "operator": formula.operator.value if formula.operator else None,
            "complexity_score": len(formula.quantifiers) + len(formula.predicates)
        }
    
    def _extract_logical_form(self, nlp_result: AnalysisResult) -> Optional[str]:
        """Extract logical form from NLP analysis"""
        # Simple logical form extraction based on entities and intent
        if nlp_result.intent.value == "question":
            # Try to form a question pattern
            entities = [e.text for e in nlp_result.entities if e.entity_type.value in ["PERSON", "OBJECT"]]
            if entities:
                return f"?({entities[0]})"
        
        elif nlp_result.sentiment.value == "positive":
            return f"Positive({', '.join(nlp_result.keywords[:3])})"
        
        elif nlp_result.sentiment.value == "negative":
            return f"Negative({', '.join(nlp_result.keywords[:3])})"
        
        return None
    
    def _generate_natural_response(self, nlp_result: AnalysisResult, logical_form: Optional[str]) -> str:
        """Generate natural language response"""
        if nlp_result.intent.value == "question":
            if nlp_result.entities:
                entity_types = [e.entity_type.value for e in nlp_result.entities]
                return f"I found {len(nlp_result.entities)} entities: {', '.join(entity_types)}. Let me analyze your question about these."
            else:
                return "I understand you're asking a question. Could you provide more specific entities or context?"
        
        elif nlp_result.intent.value == "statement":
            if nlp_result.sentiment.value == "positive":
                return "I sense positive sentiment in your statement. This appears to be expressing something favorable."
            elif nlp_result.sentiment.value == "negative":
                return "I detect negative sentiment in your statement. This seems to express concern or dissatisfaction."
            else:
                return "I've processed your statement. The sentiment appears neutral."
        
        elif nlp_result.intent.value == "command":
            return f"I understand you're requesting: {', '.join(nlp_result.keywords)}. Let me process this for you."
        
        else:
            return f"I've analyzed your input and identified {len(nlp_result.entities)} entities and {len(nlp_result.keywords)} key concepts."
    
    def _calculate_complexity(self, expression) -> int:
        """Calculate complexity of a propositional logic expression"""
        if expression.operator is None:
            return 1
        
        complexity = 1
        for operand in expression.operands:
            if hasattr(operand, 'operator'):
                complexity += self._calculate_complexity(operand)
            else:
                complexity += 1
        
        return complexity
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get application statistics"""
        total_requests = len(self.processing_history)
        successful_requests = sum(1 for r in self.processing_history if r.success)
        failed_requests = total_requests - successful_requests
        
        avg_processing_time = 0
        if total_requests > 0:
            avg_processing_time = sum(r.processing_time for r in self.processing_history) / total_requests
        
        logic_type_stats = {}
        for result in self.processing_history:
            logic_type = result.request.logic_type
            if logic_type not in logic_type_stats:
                logic_type_stats[logic_type] = {"total": 0, "success": 0}
            logic_type_stats[logic_type]["total"] += 1
            if result.success:
                logic_type_stats[logic_type]["success"] += 1
        
        return {
            "total_requests": total_requests,
            "successful_requests": successful_requests,
            "failed_requests": failed_requests,
            "success_rate": successful_requests / total_requests if total_requests > 0 else 0,
            "average_processing_time": avg_processing_time,
            "logic_type_statistics": logic_type_stats,
            "knowledge_base": {
                "facts": len(self.knowledge_base.facts),
                "rules": len(self.knowledge_base.rules)
            },
            "configuration": self.config.get("settings", {}),
            "uptime": datetime.now().isoformat()
        }
    
    def export_history(self, format: str = "json") -> str:
        """Export processing history"""
        if format.lower() == "json":
            return json.dumps([asdict(result) for result in self.processing_history], indent=2)
        else:
            raise ValueError(f"Unsupported export format: {format}")
    
    def clear_history(self):
        """Clear processing history"""
        self.processing_history.clear()
        logger.info("Processing history cleared")

# Web API Interface (Simple Flask-like interface)
class LokeshAIAPI:
    """Simple API interface for Lokesh.ai"""
    
    def __init__(self, app: LokeshAI):
        self.app = app
    
    def process_query(self, query: str, logic_type: str = "fol", config: Dict[str, Any] = None) -> Dict[str, Any]:
        """Process a query via API"""
        request = ProcessingRequest(
            query=query,
            logic_type=logic_type,
            config=config or {}
        )
        
        result = self.app.process_request(request)
        
        return {
            "success": result.success,
            "result": result.result,
            "error": result.error,
            "processing_time": result.processing_time,
            "metadata": result.metadata
        }
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get application statistics"""
        return self.app.get_statistics()
    
    def get_knowledge_base(self) -> str:
        """Get knowledge base as JSON"""
        return self.app.knowledge_base.to_json()
    
    def add_fact(self, fact: str) -> Dict[str, Any]:
        """Add a fact to the knowledge base"""
        try:
            self.app.knowledge_base.add_fact_from_string(fact)
            return {"success": True, "message": f"Fact added: {fact}"}
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def add_rule(self, rule: str) -> Dict[str, Any]:
        """Add a rule to the knowledge base"""
        try:
            self.app.knowledge_base.add_rule_from_string(rule)
            return {"success": True, "message": f"Rule added: {rule}"}
        except Exception as e:
            return {"success": False, "error": str(e)}

# Main execution
if __name__ == "__main__":
    # Create application
    app = LokeshAI()
    
    # Create API interface
    api = LokeshAIAPI(app)
    
    # Test queries
    test_queries = [
        ("All men are mortal. Socrates is a man. Is Socrates mortal?", "fol"),
        ("(P ∧ Q) → R", "propositional"),
        ("What is the capital of France?", "natural"),
        ("P → Q", "propositional"),
        ("forall x (Man(x) → Mortal(x))", "fol")
    ]
    
    print("=== Lokesh.ai Test Run ===")
    
    for query, logic_type in test_queries:
        print(f"\nQuery: {query} (Type: {logic_type})")
        result = api.process_query(query, logic_type)
        
        if result["success"]:
            print(f"✓ Processed successfully in {result['processing_time']:.3f}s")
            if "type" in result["result"]:
                print(f"  Type: {result['result']['type']}")
            if "explanation" in result["result"]:
                print(f"  Explanation: {result['result']['explanation'][:100]}...")
        else:
            print(f"✗ Error: {result['error']}")
    
    # Print statistics
    print("\n=== Statistics ===")
    stats = api.get_statistics()
    print(f"Total requests: {stats['total_requests']}")
    print(f"Success rate: {stats['success_rate']:.2%}")
    print(f"Average processing time: {stats['average_processing_time']:.3f}s")
    
    print("\n=== Knowledge Base ===")
    kb_stats = stats["knowledge_base"]
    print(f"Facts: {kb_stats['facts']}")
    print(f"Rules: {kb_stats['rules']}")
    
    print("\n=== Lokesh.ai Test Complete ===")