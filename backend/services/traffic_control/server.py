"""
gRPC Server for Traffic Control
Low-latency communication with traffic light controllers (PLCs)
"""
import asyncio
import grpc
from concurrent import futures
from typing import Optional

from proto import traffic_control_pb2_grpc as pb2_grpc
from proto import traffic_control_pb2 as pb2
from services.traffic_control.service import TrafficControlService
from utils.logging import setup_logging
from utils.config import get_settings

logger = setup_logging()
settings = get_settings()


async def start_grpc_server() -> Optional[grpc.Server]:
    """
    Start the gRPC server for traffic control
    Note: gRPC server runs synchronously, so we wrap it in a thread
    """
    try:
        import threading
        
        def _start_server():
            # Create gRPC server with thread pool
            server = grpc.server(
                futures.ThreadPoolExecutor(max_workers=10),
                options=[
                    ('grpc.keepalive_time_ms', 30000),
                    ('grpc.keepalive_timeout_ms', 5000),
                    ('grpc.keepalive_permit_without_calls', True),
                    ('grpc.http2.max_pings_without_data', 0),
                    ('grpc.http2.min_time_between_pings_ms', 10000),
                    ('grpc.http2.min_ping_interval_without_data_ms', 300000),
                ]
            )
            
            # Add service
            pb2_grpc.add_TrafficControlServiceServicer_to_server(
                TrafficControlService(),
                server
            )
            
            # Listen on port
            listen_addr = f'{settings.GRPC_HOST}:{settings.GRPC_PORT}'
            server.add_insecure_port(listen_addr)
            
            # Start server
            server.start()
            logger.info(f"gRPC server started on {listen_addr}")
            
            # Wait for termination
            server.wait_for_termination()
        
        # Start server in background thread
        server_thread = threading.Thread(target=_start_server, daemon=True)
        server_thread.start()
        
        # Return a mock object to track the thread
        # In a real implementation, you might want a proper wrapper
        class ServerWrapper:
            def stop(self, grace=5):
                # Server will stop when main process exits (daemon thread)
                logger.info("gRPC server shutdown requested")
        
        return ServerWrapper()
        
    except Exception as e:
        logger.error(f"Failed to start gRPC server: {e}", exc_info=True)
        return None

