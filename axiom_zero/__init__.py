from axiom_zero.axiom_zero import AxiomZero
from axiom_zero.agent.proof_agent import ProofAgent
from axiom_zero.parser.python_parser import PythonParser
from axiom_zero.generator.lean_generator import LeanGenerator
from axiom_zero.verifier.lean_verifier import LeanVerifier

# Handle optional dependencies gracefully
try:
    from axiom_zero.verifier.leandojo_verifier import LeanDojoVerifier
except ImportError:
    LeanDojoVerifier = None
    print("Warning: LeanDojoVerifier not available")

try:
    from axiom_zero.environment.verification_env import VerificationEnvironment
except ImportError:
    VerificationEnvironment = None
    print("Warning: VerificationEnvironment not available")

try:
    from axiom_zero.translation.hybrid_translator import HybridTranslator
except ImportError:
    HybridTranslator = None
    print("Warning: HybridTranslator not available")

__version__ = "1.0.0"
__all__ = [
    "AxiomZero",
    "ProofAgent",
    "PythonParser", 
    "LeanGenerator",
    "LeanVerifier"
]
