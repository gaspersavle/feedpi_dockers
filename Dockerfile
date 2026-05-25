FROM ros:humble-ros-base

# Install necessary dependencies
RUN apt-get update && apt-get install -y \
    python3-pip \
    python3-gpiozero \
    git \
    neovim \
    wget \
    curl \
    iputils-ping \
    net-tools \
    && rm -rf /var/lib/apt/lists/*

# Create workspace
WORKDIR /ros_ws/src

CMD ["bash"]
