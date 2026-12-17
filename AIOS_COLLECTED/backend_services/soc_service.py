import os
import psutil


class SOCService:

    @staticmethod
    def get_status():

        cpu = round(psutil.cpu_percent(interval=0.5), 2)

        memory = round(
            psutil.virtual_memory().percent,
            2
        )

        disk = round(
            psutil.disk_usage("/").percent,
            2
        )

        if cpu > 85 or memory > 85:

            threat = "High"

            status = "Critical"

        elif cpu > 60 or memory > 60:

            threat = "Medium"

            status = "Warning"

        else:

            threat = "Low"

            status = "Protected"

        return {

            "status": status,

            "threat_level": threat,

            "cpu": cpu,

            "memory": memory,

            "disk": disk,

            "network": "Healthy"

        }