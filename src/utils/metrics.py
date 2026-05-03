import logging
from collections import deque
from src.utils.config import Config

logger = logging.getLogger(f"Metrics-{Config.NODE_ID}")

class PerformanceMonitor:
    def __init__(self, window_size=10):
        # Menyimpan history waktu pemrosesan terakhir (sliding window)
        self.processing_times = deque(maxlen=window_size)
        self.anomaly_threshold_multiplier = 2.0  # Jika x2 dari rata-rata = Anomaly

    def record_processing_time(self, time_taken: float):
        self.processing_times.append(time_taken)

    def detect_anomaly(self, current_time_taken: float) -> bool:
        if len(self.processing_times) < 5:
            # Belum cukup data untuk membuat prediksi
            return False
            
        # Hitung Simple Moving Average (SMA)
        avg_time = sum(self.processing_times) / len(self.processing_times)
        
        # Jika waktu sekarang jauh lebih lambat dari rata-rata history (Anomaly)
        if current_time_taken > (avg_time * self.anomaly_threshold_multiplier):
            logger.warning(
                f"🚨 ANOMALY DETECTED! Processing took {current_time_taken:.2f}s "
                f"(Normal avg: {avg_time:.2f}s). System might be overloaded."
            )
            return True
        return False