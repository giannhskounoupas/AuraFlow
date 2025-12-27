"""
Script to generate Python code from Protocol Buffer definitions
"""
import subprocess
import sys
from pathlib import Path

def generate_proto():
    """Generate Python code from .proto files"""
    proto_dir = Path(__file__).parent.parent / "proto"
    proto_file = proto_dir / "traffic_control.proto"
    
    if not proto_file.exists():
        print(f"Error: {proto_file} not found")
        sys.exit(1)
    
    try:
        cmd = [
            sys.executable, "-m", "grpc_tools.protoc",
            f"-I{proto_dir}",
            f"--python_out={proto_dir}",
            f"--grpc_python_out={proto_dir}",
            str(proto_file)
        ]
        
        print(f"Running: {' '.join(cmd)}")
        result = subprocess.run(cmd, check=True, capture_output=True, text=True)
        
        print("Successfully generated Python code from .proto files")
        print(f"Generated files in: {proto_dir}")
        
    except subprocess.CalledProcessError as e:
        print(f"Error generating proto files: {e}")
        print(f"Stdout: {e.stdout}")
        print(f"Stderr: {e.stderr}")
        sys.exit(1)
    except FileNotFoundError:
        print("Error: grpc_tools.protoc not found. Install with: pip install grpcio-tools")
        sys.exit(1)

if __name__ == "__main__":
    generate_proto()

