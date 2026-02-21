FROM registry.snowflakecomputing.com/snowflake/images/snowflake_images/st_plat/runtime/x86/runtime_image/snowbooks:1.9.2-py312 

# ---------- WORKAROUND PARA ELIMINAR ----------
# ---------- A partir de aquí no tocar ----------

# ---------- MLRS SAFE FLAGS ----------
    ENV MAMBA_SKIP_ACTIVATE=1
    ENV MAMBA_NO_BANNER=1
    ENV PYTHONUNBUFFERED=1
    
    # Forzar bash real en RUN layers
    SHELL ["/bin/bash", "-lc"]
    
    # ---------- Dependencias básicas que MLRS espera ----------
    RUN apt-get update && apt-get install -y \
        bash \
        ca-certificates \
        curl \
        && rm -rf /var/lib/apt/lists/*
    
    RUN echo '#!/bin/bash' > /start_headless && \
        echo 'set -e' >> /start_headless && \
        echo 'echo "[MLRS headless wrapper] args: $@"' >> /start_headless && \
        echo 'if [ -f /mnt/job_stage/system/startup.sh ]; then' >> /start_headless && \
        echo '  exec bash /mnt/job_stage/system/startup.sh "$@"' >> /start_headless && \
        echo 'fi' >> /start_headless && \
        echo 'exec python "$@"' >> /start_headless && \
        chmod +x /start_headless