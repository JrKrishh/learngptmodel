"""
Configuration for LearnGPT Lightweight Architecture
Optimized for GTX 1050 Ti (4GB VRAM)
Updated with recommended model combo (lean & sharp)
"""

import os
import torch
from typing import Dict, List, Any

class Config:
    # Hardware Configuration
    DEVICE = "cuda" if torch.cuda.is_available() else "cpu"
    GPU_MEMORY_LIMIT = 4 * 1024 * 1024 * 1024  # 4GB for GTX 1050 Ti
    CPU_MEMORY_LIMIT = 8 * 1024 * 1024 * 1024  # 8GB RAM
    
    # Model Configuration
    BASE_MODEL = "Qwen/Qwen2.5-3B-Instruct"  # 3B base model for tutoring
    QUANTIZATION = "4bit"  # 4-bit quantization for memory efficiency
    MAX_SEQUENCE_LENGTH = 2048
    BATCH_SIZE = 1  # Single batch for memory efficiency
    
    # Router Configuration
    ROUTER_MODEL = "microsoft/Phi-2"  # 2.7B router model (available alternative)
    ROUTER_MAX_LENGTH = 512
    
    # RAG Configuration
    EMBEDDING_MODEL = "BAAI/bge-small-en-v1.5"  # 384d embeddings
    VECTOR_DIMENSION = 384
    
    # Optional Server Uplift Model
    UPLIFT_MODEL = "Qwen/Qwen2.5-7B-Instruct"  # 7B model for fallback on hard queries
    
    # LoRA Configuration
    LORA_R = 16
    LORA_ALPHA = 32
    LORA_DROPOUT = 0.1
    
    # Subject-specific LoRA adapters
    SUBJECT_ADAPTERS = {
        "math": "adapters/math.lora",
        "physics": "adapters/physics.lora", 
        "chemistry": "adapters/chemistry.lora",
        "biology": "adapters/bio.lora"
    }
    
    # RAG Configuration
    VECTOR_DB_PATH = "data/vector_db"
    CHUNK_SIZE = 256
    CHUNK_OVERLAP = 50
    TOP_K_RETRIEVAL = 5
    
    # Mastery Configuration
    MASTERY_UPDATE_RATE = 0.18
    DIFFICULTY_BONUS = 0.04
    INCORRECT_PENALTY = 0.7
    
    # API Configuration
    HOST = "0.0.0.0"
    PORT = 8000
    MAX_CONCURRENT_REQUESTS = 10
    
    # Database Configuration
    DATABASE_URL = "sqlite:///data/learngpt_lightweight.db"
    
    # Output Schema
    OUTPUT_SCHEMA = {
        "mode": ["practice", "explain", "exam"],
        "block_types": ["probe", "hint", "outline", "solution"],
        "citation_format": {"title": str, "loc": str},
        "tags": ["formula_mixup", "unit_error", "concept_misunderstanding"]
    }
    
    # Skill Graph (CBSE Class 9-10)
    SKILL_GRAPH = {
        "math": {
            "algebra": ["ALG.QE.DISC", "ALG.LINEAR.SOLVE", "ALG.FACTOR"],
            "geometry": ["GEO.TRIANGLE", "GEO.CIRCLE", "GEO.AREA"],
            "trigonometry": ["TRIG.RATIOS", "TRIG.IDENTITIES", "TRIG.APPLICATIONS"],
            "statistics": ["STAT.MEAN", "STAT.MEDIAN", "STAT.PROBABILITY"]
        },
        "physics": {
            "mechanics": ["MECH.MOTION", "MECH.FORCE", "MECH.ENERGY"],
            "optics": ["OPT.LIGHT", "OPT.LENS", "OPT.MIRROR"],
            "electricity": ["ELEC.CURRENT", "ELEC.CIRCUIT", "ELEC.MAGNETISM"]
        },
        "chemistry": {
            "reactions": ["CHEM.BALANCE", "CHEM.TYPES", "CHEM.RATES"],
            "atoms": ["CHEM.STRUCTURE", "CHEM.BONDING", "CHEM.PERIODIC"]
        },
        "biology": {
            "cells": ["BIO.CELL.STRUCTURE", "BIO.CELL.DIVISION", "BIO.TISSUES"],
            "life_processes": ["BIO.NUTRITION", "BIO.RESPIRATION", "BIO.TRANSPORT"]
        }
    }
    
    # Misconception Tags
    MISCONCEPTION_TAGS = {
        "math": {
            "ALG.QE.DISC": ["sign_error", "formula_mixup"],
            "GEO.TRIANGLE": ["angle_sum", "side_length"],
            "TRIG.RATIOS": ["ratio_mixup", "angle_unit"]
        },
        "physics": {
            "MECH.MOTION": ["velocity_acceleration", "direction"],
            "OPT.LENS": ["lens_sign", "image_type"],
            "ELEC.CURRENT": ["current_direction", "voltage_drop"]
        },
        "chemistry": {
            "CHEM.BALANCE": ["coefficient_error", "element_count"],
            "CHEM.BONDING": ["bond_type", "electron_count"]
        },
        "biology": {
            "BIO.CELL.STRUCTURE": ["organelle_function", "cell_type"],
            "BIO.NUTRITION": ["nutrient_type", "digestion_process"]
        }
    }

# Global config instance
config = Config()
