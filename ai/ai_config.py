"""
Unified AI configuration management system.
Maintains all available AI types with their properties and requirements.
"""

import json
import time
from typing import Dict, List, Any, Optional, Tuple
from pathlib import Path
from dataclasses import dataclass, asdict
from enum import Enum

class AIType(Enum):
    """Enumeration of available AI types."""
    RANDOM = "Random"
    MINIMAX = "Minimax"
    ADVANCED_MINIMAX = "Advanced Minimax"
    MCTS = "MCTS"
    NEURAL_NETWORK = "Neural Network"
    UNIFIED_AI = "Unified AI"

@dataclass
class AIConfiguration:
    """Configuration for an AI type."""
    id: str
    name: str
    description: str
    requires_depth: bool
    default_depth: int
    min_depth: int
    max_depth: int
    requires_model: bool
    default_model_path: str
    requires_gpu: bool
    supported_games: List[str]
    import_path: str
    class_name: str
    parameters: Dict[str, Any]
    available: bool = True
    error_message: Optional[str] = None

@dataclass
class AIInstance:
    """Represents an instantiated AI with its configuration."""
    ai_type: AIType
    instance: Any
    name: str
    configuration: AIConfiguration
    player: Any
    parameters: Dict[str, Any]

class AIConfigManager:
    """Manages AI configurations and instantiation."""

    def __init__(self, config_file: Optional[str] = None):
        """Initialize AI configuration manager."""
        self.config_file = config_file or Path(__file__).parent / "ai_types.json"
        self.configurations: Dict[str, AIConfiguration] = {}
        self.load_configurations()

    def load_configurations(self):
        """Load AI configurations from file or create defaults."""
        try:
            if self.config_file.exists():
                with open(self.config_file, 'r') as f:
                    data = json.load(f)

                for ai_id, config_data in data.items():
                    self.configurations[ai_id] = AIConfiguration(**config_data)

                print(f"[AIConfig] Loaded {len(self.configurations)} AI configurations from {self.config_file}")
            else:
                print(f"[AIConfig] Config file not found, creating default configurations")
                self.create_default_configurations()
        except Exception as e:
            print(f"[AIConfig] Error loading configurations: {e}")
            print("[AIConfig] Creating default configurations")
            self.create_default_configurations()

    def create_default_configurations(self):
        """Create default AI configurations."""
        default_configs = {
            AIType.RANDOM.value: AIConfiguration(
                id=AIType.RANDOM.value,
                name=AIType.RANDOM.value,
                description="Simple AI that makes random valid moves",
                requires_depth=False,
                default_depth=1,
                min_depth=1,
                max_depth=1,
                requires_model=False,
                default_model_path="",
                requires_gpu=False,
                supported_games=["Amazon", "Gomoku"],
                import_path="ai.random_ai",
                class_name="RandomAI",
                parameters={},
                available=True
            ),

            AIType.MINIMAX.value: AIConfiguration(
                id=AIType.MINIMAX.value,
                name=AIType.MINIMAX.value,
                description="Classic minimax algorithm with alpha-beta pruning",
                requires_depth=True,
                default_depth=3,
                min_depth=1,
                max_depth=6,
                requires_model=False,
                default_model_path="",
                requires_gpu=False,
                supported_games=["Amazon", "Gomoku"],
                import_path="ai.minimax_ai",
                class_name="MinimaxAI",
                parameters={},
                available=True
            ),

            AIType.ADVANCED_MINIMAX.value: AIConfiguration(
                id=AIType.ADVANCED_MINIMAX.value,
                name=AIType.ADVANCED_MINIMAX.value,
                description="Enhanced minimax with improved evaluation and pruning",
                requires_depth=True,
                default_depth=4,
                min_depth=2,
                max_depth=6,
                requires_model=False,
                default_model_path="",
                requires_gpu=False,
                supported_games=["Amazon", "Gomoku"],
                import_path="ai.advanced_minimax_ai",
                class_name="AdvancedMinimaxAI",
                parameters={},
                available=False,  # Will be checked at runtime
                error_message="Requires ai.advanced_minimax_ai module"
            ),

            AIType.MCTS.value: AIConfiguration(
                id=AIType.MCTS.value,
                name=AIType.MCTS.value,
                description="Monte Carlo Tree Search with UCB1 selection",
                requires_depth=False,
                default_depth=1,
                min_depth=1,
                max_depth=1,
                requires_model=False,
                default_model_path="",
                requires_gpu=False,
                supported_games=["Amazon", "Gomoku"],
                import_path="ai.mcts_ai",
                class_name="MCTSAI",
                parameters={
                    "simulations": 1000,
                    "time_limit": 5.0,
                    "exploration_constant": 1.41
                },
                available=False,  # Will be checked at runtime
                error_message="Requires ai.mcts_ai module"
            ),

            AIType.NEURAL_NETWORK.value: AIConfiguration(
                id=AIType.NEURAL_NETWORK.value,
                name=AIType.NEURAL_NETWORK.value,
                description="Deep neural network based AI using trained models",
                requires_depth=False,
                default_depth=1,
                min_depth=1,
                max_depth=1,
                requires_model=True,
                default_model_path="models/latest_model.pt",
                requires_gpu=False,
                supported_games=["Amazon", "Gomoku"],
                import_path="ai.neural_network_ai",
                class_name="NeuralNetworkAI",
                parameters={
                    "device": "auto",
                    "model_path": "models/latest_model.pt",
                    "batch_size": 32
                },
                available=False,  # Will be checked at runtime
                error_message="Requires ai.neural_network_ai module and PyTorch"
            ),

            AIType.UNIFIED_AI.value: AIConfiguration(
                id=AIType.UNIFIED_AI.value,
                name=AIType.UNIFIED_AI.value,
                description="Adaptive AI that combines multiple strategies",
                requires_depth=False,
                default_depth=3,
                min_depth=1,
                max_depth=6,
                requires_model=False,
                default_model_path="",
                requires_gpu=False,
                supported_games=["Amazon", "Gomoku"],
                import_path="ai.unified_ai",
                class_name="UnifiedAI",
                parameters={
                    "strategy": "adaptive",
                    "learning_rate": 0.01
                },
                available=False,  # Will be checked at runtime
                error_message="Requires ai.unified_ai module"
            )
        }

        self.configurations = default_configs
        self.save_configurations()

    def save_configurations(self):
        """Save AI configurations to file."""
        try:
            # Create backup
            if self.config_file.exists():
                backup_file = self.config_file.with_suffix('.json.bak')
                import shutil
                shutil.copy2(self.config_file, backup_file)

            # Save current configurations
            configs_dict = {ai_id: asdict(config) for ai_id, config in self.configurations.items()}
            with open(self.config_file, 'w') as f:
                json.dump(configs_dict, f, indent=2)

            print(f"[AIConfig] Saved {len(self.configurations)} AI configurations to {self.config_file}")
        except Exception as e:
            print(f"[AIConfig] Error saving configurations: {e}")

    def check_availability(self):
        """Check which AI configurations are actually available."""
        for ai_id, config in self.configurations.items():
            try:
                # Try to import AI class
                module = __import__(config.import_path, fromlist=[config.class_name])
                ai_class = getattr(module, config.class_name)
                config.available = True
                config.error_message = None
                print(f"[AIConfig] [OK] {config.name} is available")
            except ImportError as e:
                config.available = False
                config.error_message = f"Import error: {e}"
                print(f"[AIConfig] [X] {config.name} not available: {e}")
            except Exception as e:
                config.available = False
                config.error_message = f"Error: {e}"
                print(f"[AIConfig] [X] {config.name} error: {e}")

    def get_available_ai_types(self) -> List[str]:
        """Get list of available AI type names."""
        return [config.name for config in self.configurations.values() if config.available]

    def get_all_ai_types(self) -> List[str]:
        """Get list of all AI type names (including unavailable)."""
        return [config.name for config in self.configurations.values()]

    def get_configuration(self, ai_name: str) -> Optional[AIConfiguration]:
        """Get configuration for a specific AI type."""
        for config in self.configurations.values():
            if config.name == ai_name or config.id == ai_name:
                return config
        return None

    def create_ai_instance(self, ai_name: str, player, depth: int = 3,
                          parameters: Optional[Dict[str, Any]] = None) -> Optional[Any]:
        """Create an AI instance of specified type."""
        config = self.get_configuration(ai_name)
        if not config:
            print(f"[AIConfig] Unknown AI type: {ai_name}")
            return None

        if not config.available:
            print(f"[AIConfig] AI {ai_name} is not available: {config.error_message}")
            # Try fallback to Random
            fallback_config = self.get_configuration(AIType.RANDOM.value)
            if fallback_config and fallback_config.available:
                print(f"[AIConfig] Falling back to {fallback_config.name}")
                config = fallback_config
            else:
                return None

        try:
            # Import AI class
            module = __import__(config.import_path, fromlist=[config.class_name])
            ai_class = getattr(module, config.class_name)

            # Prepare instance name
            instance_name = f"{config.name}_{player.name}"

            # Merge parameters
            final_parameters = config.parameters.copy()
            if parameters:
                final_parameters.update(parameters)

            # Handle special cases based on AI type
            if config.id == AIType.RANDOM.value:
                # RandomAI only needs player and name
                return ai_class(player, instance_name)

            elif config.id == AIType.MINIMAX.value:
                # MinimaxAI needs player, depth, and name
                actual_depth = depth if config.requires_depth else config.default_depth
                return ai_class(player, actual_depth, instance_name)

            elif config.id == AIType.ADVANCED_MINIMAX.value:
                # AdvancedMinimaxAI needs player, max_depth, and name
                actual_depth = depth if config.requires_depth else config.default_depth
                return ai_class(player, actual_depth, instance_name)

            elif config.id == AIType.MCTS.value:
                simulations = final_parameters.get("simulations", 1000)
                time_limit = final_parameters.get("time_limit", 5.0)
                return ai_class(player, instance_name, simulations=simulations, time_limit=time_limit)

            elif config.id == AIType.NEURAL_NETWORK.value:
                model_path = final_parameters.get("model_path", config.default_model_path)
                device = final_parameters.get("device", "auto")

                # Handle auto device selection
                if device == "auto":
                    try:
                        import torch
                        device = 'cuda' if torch.cuda.is_available() else 'cpu'
                    except ImportError:
                        device = 'cpu'

                return ai_class(
                    player=player,
                    model_path=model_path,
                    device=device,
                    name=instance_name
                )

            elif config.id == AIType.UNIFIED_AI.value:
                strategy = final_parameters.get("strategy", "adaptive")
                actual_depth = depth if config.requires_depth else config.default_depth
                # UnifiedAI needs player, name, strategy, and depth
                return ai_class(player, instance_name, strategy=strategy, depth=actual_depth)

            else:
                # Generic case
                if config.requires_depth:
                    return ai_class(player, depth, instance_name)
                else:
                    return ai_class(player, instance_name)

        except ImportError as e:
            print(f"[AIConfig] Cannot import {ai_name}: {e}")
            return None
        except Exception as e:
            print(f"[AIConfig] Error creating {ai_name}: {e}")
            return None

    def get_ai_menu_items(self) -> List[Tuple[str, str]]:
        """Get AI items for menu (name, description)."""
        items = []
        for config in self.configurations.values():
            if config.available:
                status = "[OK]" if config.available else "[X]"
                items.append((config.name, f"{config.description} {status}"))
        return items

    def validate_ai_parameters(self, ai_name: str, parameters: Dict[str, Any]) -> Tuple[bool, str]:
        """Validate AI parameters."""
        config = self.get_configuration(ai_name)
        if not config:
            return False, f"Unknown AI type: {ai_name}"

        if not config.available:
            return False, f"AI {ai_name} is not available: {config.error_message}"

        # Validate depth if required
        if config.requires_depth and "depth" in parameters:
            depth = parameters["depth"]
            if depth < config.min_depth or depth > config.max_depth:
                return False, f"Depth must be between {config.min_depth} and {config.max_depth}"

        # Validate model path if required
        if config.requires_model and "model_path" in parameters:
            model_path = parameters["model_path"]
            if model_path and not Path(model_path).exists():
                return False, f"Model file not found: {model_path}"

        return True, "Valid"

# Global AI configuration manager
_global_ai_config_manager = None

def get_ai_config_manager() -> AIConfigManager:
    """Get the global AI configuration manager instance."""
    global _global_ai_config_manager
    if _global_ai_config_manager is None:
        _global_ai_config_manager = AIConfigManager()
        _global_ai_config_manager.check_availability()
    return _global_ai_config_manager

def get_available_ai_types() -> List[str]:
    """Get list of available AI types."""
    manager = get_ai_config_manager()
    return manager.get_available_ai_types()

def get_all_ai_types() -> List[str]:
    """Get list of all AI types."""
    manager = get_ai_config_manager()
    return manager.get_all_ai_types()

def create_ai(ai_name: str, player, depth: int = 3,
              parameters: Optional[Dict[str, Any]] = None) -> Optional[Any]:
    """Create an AI instance using global manager."""
    manager = get_ai_config_manager()
    return manager.create_ai_instance(ai_name, player, depth, parameters)