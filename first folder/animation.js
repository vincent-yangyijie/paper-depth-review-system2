document.addEventListener('DOMContentLoaded', () => {
    // 获取元素
    const container = document.querySelector('.container');
    const text = document.getElementById('bouncingText');
    
    // 获取容器和文本的尺寸
    const containerRect = container.getBoundingClientRect();
    const textRect = text.getBoundingClientRect();
    
    // 计算可移动的最大范围
    const maxX = containerRect.width - textRect.width;
    const maxY = containerRect.height - textRect.height;
    
    // 设置初始位置（居中）
    let posX = maxX / 2;
    let posY = maxY / 2;
    
    // 设置随机初始速度（较慢）
    let speedX = (Math.random() * 2 - 1) * 1.5;
    let speedY = (Math.random() * 2 - 1) * 1.5;
    
    // 确保速度不会太小
    if (Math.abs(speedX) < 0.5) speedX = speedX > 0 ? 0.5 : -0.5;
    if (Math.abs(speedY) < 0.5) speedY = speedY > 0 ? 0.5 : -0.5;
    
    // 更新文本位置
    function updatePosition() {
        // 移动文本
        posX += speedX;
        posY += speedY;
        
        // 检查X轴边界碰撞
        if (posX <= 0) {
            posX = 0;
            speedX = -speedX;
        } else if (posX >= maxX) {
            posX = maxX;
            speedX = -speedX;
        }
        
        // 检查Y轴边界碰撞
        if (posY <= 0) {
            posY = 0;
            speedY = -speedY;
        } else if (posY >= maxY) {
            posY = maxY;
            speedY = -speedY;
        }
        
        // 应用新位置
        text.style.left = `${posX}px`;
        text.style.top = `${posY}px`;
        
        // 每隔一段时间轻微改变速度方向，增加随机性
        if (Math.random() < 0.01) {
            speedX += (Math.random() * 0.4 - 0.2);
            speedY += (Math.random() * 0.4 - 0.2);
            
            // 限制最大速度
            speedX = Math.max(-2, Math.min(2, speedX));
            speedY = Math.max(-2, Math.min(2, speedY));
            
            // 防止速度太小
            if (Math.abs(speedX) < 0.5) speedX = speedX > 0 ? 0.5 : -0.5;
            if (Math.abs(speedY) < 0.5) speedY = speedY > 0 ? 0.5 : -0.5;
        }
        
        // 继续动画循环
        requestAnimationFrame(updatePosition);
    }
    
    // 开始动画
    updatePosition();
    
    // 当浏览器窗口调整大小时更新参数
    window.addEventListener('resize', () => {
        const newContainerRect = container.getBoundingClientRect();
        const newTextRect = text.getBoundingClientRect();
        
        // 重新计算最大范围
        const newMaxX = newContainerRect.width - newTextRect.width;
        const newMaxY = newContainerRect.height - newTextRect.height;
        
        // 确保当前位置在有效范围内
        posX = Math.min(posX, newMaxX);
        posY = Math.min(posY, newMaxY);
        
        // 更新最大值
        maxX = newMaxX;
        maxY = newMaxY;
    });
}); 