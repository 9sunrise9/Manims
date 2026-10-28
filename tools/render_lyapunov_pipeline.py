#!/usr/bin/env python3
"""
Automated Lyapunov Stability Video Rendering Pipeline

This script provides automated rendering capabilities for Lyapunov stability theory
animations using Manim. It includes quality profiles, batch processing, progress 
tracking, error handling, and output management.

Author: Automated Pipeline Generator
Created: 2026-04-29
"""

import os
import sys
import json
import logging
import subprocess
import time
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass
from enum import Enum

# Configuration Classes
class QualityProfile(Enum):
    """Quality profiles for video rendering"""
    PREVIEW = "preview"      # 480p, 15fps - quick preview
    STANDARD = "standard"    # 720p, 30fps - standard quality  
    HIGH = "high"           # 1080p, 30fps - high quality
    ULTRA = "ultra"         # 4K, 30fps - ultra high quality

@dataclass
class RenderConfig:
    """Configuration for rendering operations"""
    quality_profile: QualityProfile
    output_dir: Path
    scene_file: Path
    scenes_to_render: List[str]
    enable_logging: bool = True
    max_retries: int = 3
    concurrent_renders: int = 1
    
class RenderPipeline:
    """Main rendering pipeline controller"""
    
    def __init__(self, config_file: Optional[str] = None):
        # Lyapunov stability scenes - must be defined before config loading
        self.lyapunov_scenes = [
            'LyapunovDefinition',
            'LyapunovFunction3D', 
            'LyapunovStabilityMethod',
            'EquilibriumAnalysis'
        ]
        
        self.config = self._load_config(config_file)
        self.logger = self._setup_logging()
        self.render_stats = {
            'total_scenes': 0,
            'successful_renders': 0,
            'failed_renders': 0,
            'start_time': None,
            'end_time': None
        }
        
        # Quality profile settings
        self.quality_settings = {
            QualityProfile.PREVIEW: {
                'resolution': '854x480',
                'frame_rate': 15,
                'quality': '-ql'
            },
            QualityProfile.STANDARD: {
                'resolution': '1280x720', 
                'frame_rate': 30,
                'quality': '-qm'
            },
            QualityProfile.HIGH: {
                'resolution': '1920x1080',
                'frame_rate': 30,
                'quality': '-qh'
            },
            QualityProfile.ULTRA: {
                'resolution': '3840x2160',
                'frame_rate': 30,
                'quality': '-qk'
            }
        }

    def _load_config(self, config_file: Optional[str]) -> RenderConfig:
        """Load configuration from file or use defaults"""
        if config_file and Path(config_file).exists():
            with open(config_file, 'r') as f:
                config_data = json.load(f)
            return RenderConfig(**config_data)
        else:
            # Default configuration
            return RenderConfig(
                quality_profile=QualityProfile.STANDARD,
                output_dir=Path('./rendered_videos'),
                # Source lives in the archived black-background topic folder.
                scene_file=Path(__file__).resolve().parent.parent
                / 'achieve' / 'lyapunov' / 'lyapunov_stability.py',
                scenes_to_render=self.lyapunov_scenes if hasattr(self, 'lyapunov_scenes') else [],
                enable_logging=True,
                max_retries=3,
                concurrent_renders=1
            )

    def _setup_logging(self) -> logging.Logger:
        """Setup logging system with timestamps"""
        logger = logging.getLogger('RenderPipeline')
        logger.setLevel(logging.INFO)
        
        # Create logs directory
        logs_dir = Path('./logs')
        logs_dir.mkdir(exist_ok=True)
        
        # File handler with timestamp
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        log_file = logs_dir / f'render_pipeline_{timestamp}.log'
        
        file_handler = logging.FileHandler(log_file)
        console_handler = logging.StreamHandler()
        
        # Formatter
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
        file_handler.setFormatter(formatter)
        console_handler.setFormatter(formatter)
        
        logger.addHandler(file_handler)
        logger.addHandler(console_handler)
        
        return logger

    def _create_output_directories(self):
        """Create organized output directory structure"""
        base_dir = self.config.output_dir
        base_dir.mkdir(exist_ok=True)
        
        # Create subdirectories by quality
        quality_dir = base_dir / self.config.quality_profile.value
        quality_dir.mkdir(exist_ok=True)
        
        # Create timestamp subdirectory
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        session_dir = quality_dir / f'session_{timestamp}'
        session_dir.mkdir(exist_ok=True)
        
        return session_dir

    def _build_manim_command(self, scene_name: str, output_path: Path) -> List[str]:
        """Build Manim command with quality settings"""
        quality_settings = self.quality_settings[self.config.quality_profile]
        
        cmd = [
            'manim',
            str(self.config.scene_file),
            scene_name,
            quality_settings['quality'],
            '--verbosity=DEBUG',
            '--output_file', str(output_path / f'{scene_name}.mp4')
        ]
        
        return cmd

    def render_scene(self, scene_name: str, output_path: Path) -> Tuple[bool, str]:
        """Render a single scene with error handling and retries"""
        self.logger.info(f"Starting render for scene: {scene_name}")
        self.logger.info(f"Output path: {output_path}")
        self.logger.info(f"Source file: {self.config.scene_file}")
        
        for attempt in range(self.config.max_retries):
            try:
                cmd = self._build_manim_command(scene_name, output_path)
                self.logger.info(f"Executing command: {' '.join(cmd)}")
                self.logger.info(f"Working directory: {Path.cwd()}")
                
                start_time = time.time()
                result = subprocess.run(
                    cmd, 
                    capture_output=True, 
                    text=True, 
                    timeout=1800  # 30 minute timeout
                )
                end_time = time.time()
                
                duration = end_time - start_time
                
                self.logger.info(f"Command completed in {duration:.2f}s with return code: {result.returncode}")
                if result.stdout:
                    self.logger.info(f"STDOUT:\n{result.stdout}")
                if result.stderr:
                    self.logger.info(f"STDERR:\n{result.stderr}")
                
                if result.returncode == 0:
                    self.logger.info(
                        f"Scene {scene_name} rendered successfully in {duration:.2f}s"
                    )
                    return True, f"Success in {duration:.2f}s"
                else:
                    error_msg = result.stderr or result.stdout
                    self.logger.error(
                        f"Scene {scene_name} failed (attempt {attempt + 1}): {error_msg}"
                    )
                    
                    if attempt < self.config.max_retries - 1:
                        self.logger.info(f"Retrying scene {scene_name}...")
                        time.sleep(5)  # Wait before retry
                    
            except subprocess.TimeoutExpired:
                self.logger.error(f"Scene {scene_name} timed out (attempt {attempt + 1})")
                if attempt < self.config.max_retries - 1:
                    self.logger.info(f"Retrying scene {scene_name}...")
            except Exception as e:
                self.logger.error(f"Unexpected error rendering {scene_name}: {str(e)}")
                if attempt < self.config.max_retries - 1:
                    self.logger.info(f"Retrying scene {scene_name}...")
        
        return False, f"Failed after {self.config.max_retries} attempts"

    def batch_render(self) -> Dict:
        """Execute batch rendering of all configured scenes"""
        self.logger.info("Starting batch rendering pipeline")
        self.render_stats['start_time'] = datetime.now()
        
        # Create output directories
        output_path = self._create_output_directories()
        self.logger.info(f"Output directory: {output_path}")
        
        # Validate scene file exists
        if not self.config.scene_file.exists():
            self.logger.error(f"Scene file not found: {self.config.scene_file}")
            return self.render_stats
            
        # Render each scene
        self.render_stats['total_scenes'] = len(self.config.scenes_to_render)
        
        for scene_name in self.config.scenes_to_render:
            success, message = self.render_scene(scene_name, output_path)
            
            if success:
                self.render_stats['successful_renders'] += 1
            else:
                self.render_stats['failed_renders'] += 1
                
            # Log progress
            completed = self.render_stats['successful_renders'] + self.render_stats['failed_renders']
            self.logger.info(
                f"Progress: {completed}/{self.render_stats['total_scenes']} scenes completed"
            )
        
        self.render_stats['end_time'] = datetime.now()
        duration = self.render_stats['end_time'] - self.render_stats['start_time']
        
        self.logger.info(f"Batch rendering completed in {duration}")
        self.logger.info(
            f"Results: {self.render_stats['successful_renders']} successful, "
            f"{self.render_stats['failed_renders']} failed"
        )
        
        return self.render_stats

    def generate_report(self) -> str:
        """Generate rendering report"""
        if not self.render_stats['start_time']:
            return "No rendering session data available"
            
        duration = self.render_stats['end_time'] - self.render_stats['start_time']
        success_rate = (self.render_stats['successful_renders'] / 
                       self.render_stats['total_scenes'] * 100) if self.render_stats['total_scenes'] > 0 else 0
        
        report = f"""
Lyapunov Stability Video Rendering Report
=========================================
Session Started: {self.render_stats['start_time'].strftime('%Y-%m-%d %H:%M:%S')}
Session Ended: {self.render_stats['end_time'].strftime('%Y-%m-%d %H:%M:%S')}
Duration: {duration}

Quality Profile: {self.config.quality_profile.value}
Output Directory: {self.config.output_dir}

Results:
--------
Total Scenes: {self.render_stats['total_scenes']}
Successful Renders: {self.render_stats['successful_renders']}
Failed Renders: {self.render_stats['failed_renders']}
Success Rate: {success_rate:.1f}%

Configuration:
--------------
Max Retries: {self.config.max_retries}
Concurrent Renders: {self.config.concurrent_renders}
Scene File: {self.config.scene_file}
"""
        return report


def main():
    """Main entry point for the rendering pipeline"""
    print("Lyapunov Stability Video Rendering Pipeline")
    print("=" * 50)
    
    # Initialize pipeline
    try:
        pipeline = RenderPipeline()
        
        # Display configuration
        print(f"Quality Profile: {pipeline.config.quality_profile.value}")
        print(f"Scenes to render: {len(pipeline.config.scenes_to_render)}")
        print(f"Output directory: {pipeline.config.output_dir}")
        print()
        
        # Confirm execution
        # Auto-proceed with rendering in batch mode
        print("Auto-starting rendering in batch mode...")
        response = 'y'
            
        # Execute batch rendering
        stats = pipeline.batch_render()
        
        # Generate and display report
        report = pipeline.generate_report()
        print(report)
        
        # Save report to file
        report_file = Path('./logs') / f"render_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
        with open(report_file, 'w') as f:
            f.write(report)
        print(f"Report saved to: {report_file}")
        
    except KeyboardInterrupt:
        print("\nRendering interrupted by user")
    except Exception as e:
        print(f"Pipeline error: {str(e)}")
        return 1
    
    return 0


if __name__ == "__main__":
    sys.exit(main())