document.addEventListener('DOMContentLoaded', () => {
    // 获取容器元素
    const container = document.querySelector('.container');
    const text1 = document.getElementById('bouncingText1'); // 杨以杰
    const text2 = document.getElementById('bouncingText2'); // 王艳花
    
    // 为文本添加过渡效果
    text1.style.transition = 'transform 0.1s ease-out';
    text2.style.transition = 'transform 0.1s ease-out';
    
    // 获取容器尺寸
    const containerRect = container.getBoundingClientRect();
    
    // 获取文本尺寸
    const text1Rect = text1.getBoundingClientRect();
    const text2Rect = text2.getBoundingClientRect();
    
    // 计算可移动的最大范围
    const maxX1 = containerRect.width - text1Rect.width;
    const maxY1 = containerRect.height - text1Rect.height;
    const maxX2 = containerRect.width - text2Rect.width;
    const maxY2 = containerRect.height - text2Rect.height;
    
    // 生成随机速度（两个文本使用相同的基础速度方向）
    const baseSpeedX = (Math.random() * 2 - 1) * 1.5;
    const baseSpeedY = (Math.random() * 2 - 1) * 1.5;
    
    // 确保基础速度不会太小
    const normalizedBaseSpeedX = Math.abs(baseSpeedX) < 0.5 ? (baseSpeedX > 0 ? 0.5 : -0.5) : baseSpeedX;
    const normalizedBaseSpeedY = Math.abs(baseSpeedY) < 0.5 ? (baseSpeedY > 0 ? 0.5 : -0.5) : baseSpeedY;
    
    // 设置两个文本的初始速度（略微差异）
    let speedX1 = normalizedBaseSpeedX + (Math.random() * 0.2 - 0.1);
    let speedY1 = normalizedBaseSpeedY + (Math.random() * 0.2 - 0.1);
    let speedX2 = normalizedBaseSpeedX + (Math.random() * 0.2 - 0.1);
    let speedY2 = normalizedBaseSpeedY + (Math.random() * 0.2 - 0.1);
    
    // 设置随机初始位置，但保持一定距离
    let posX1 = Math.random() * (maxX1 * 0.4) + maxX1 * 0.3; // 在中间区域
    let posY1 = Math.random() * (maxY1 * 0.4) + maxY1 * 0.3;
    
    // 王艳花的位置与杨以杰保持一定距离
    let posX2 = (posX1 + 100) % maxX2;
    let posY2 = (posY1 + 80) % maxY2;
    
    // 应用初始位置
    text1.style.left = `${posX1}px`;
    text1.style.top = `${posY1}px`;
    text2.style.left = `${posX2}px`;
    text2.style.top = `${posY2}px`;
    
    console.log("容器尺寸:", containerRect.width, "x", containerRect.height);
    console.log("初始速度方向:", normalizedBaseSpeedX, normalizedBaseSpeedY);
    console.log("杨以杰初始位置:", posX1, "x", posY1);
    console.log("王艳花初始位置:", posX2, "x", posY2);
    
    // 添加碰撞变形效果
    function applyCollisionEffect(element, direction) {
        // 根据碰撞方向应用不同的变形效果
        switch(direction) {
            case 'left':
                element.style.transform = 'scaleX(0.8) translateX(-5px)';
                break;
            case 'right':
                element.style.transform = 'scaleX(0.8) translateX(5px)';
                break;
            case 'top':
                element.style.transform = 'scaleY(0.8) translateY(-5px)';
                break;
            case 'bottom':
                element.style.transform = 'scaleY(0.8) translateY(5px)';
                break;
        }
        
        // 恢复正常形状
        setTimeout(() => {
            element.style.transform = 'scale(1.05)'; // 轻微膨胀
            
            setTimeout(() => {
                element.style.transform = 'scale(1)'; // 恢复正常
            }, 100);
        }, 100);
    }
    
    // 边界碰撞动画状态
    let isAnimatingCollision1 = false;
    let isAnimatingCollision2 = false;
    
    // 更新杨以杰位置
    function updateText1() {
        // 移动文本
        posX1 += speedX1;
        posY1 += speedY1;
        
        // 检查X轴边界碰撞
        if (posX1 <= 0) {
            posX1 = 0;
            speedX1 = -speedX1;
            if (!isAnimatingCollision1) {
                isAnimatingCollision1 = true;
                applyCollisionEffect(text1, 'left');
                setTimeout(() => { isAnimatingCollision1 = false; }, 300);
            }
        } else if (posX1 >= maxX1) {
            posX1 = maxX1;
            speedX1 = -speedX1;
            if (!isAnimatingCollision1) {
                isAnimatingCollision1 = true;
                applyCollisionEffect(text1, 'right');
                setTimeout(() => { isAnimatingCollision1 = false; }, 300);
            }
        }
        
        // 检查Y轴边界碰撞
        if (posY1 <= 0) {
            posY1 = 0;
            speedY1 = -speedY1;
            if (!isAnimatingCollision1) {
                isAnimatingCollision1 = true;
                applyCollisionEffect(text1, 'top');
                setTimeout(() => { isAnimatingCollision1 = false; }, 300);
            }
        } else if (posY1 >= maxY1) {
            posY1 = maxY1;
            speedY1 = -speedY1;
            if (!isAnimatingCollision1) {
                isAnimatingCollision1 = true;
                applyCollisionEffect(text1, 'bottom');
                setTimeout(() => { isAnimatingCollision1 = false; }, 300);
            }
        }
        
        // 应用新位置
        text1.style.left = `${posX1}px`;
        text1.style.top = `${posY1}px`;
        
        // 每隔一段时间轻微改变速度方向，增加随机性
        if (Math.random() < 0.01) {
            speedX1 += (Math.random() * 0.3 - 0.15);
            speedY1 += (Math.random() * 0.3 - 0.15);
            
            // 限制最大速度
            speedX1 = Math.max(-2, Math.min(2, speedX1));
            speedY1 = Math.max(-2, Math.min(2, speedY1));
            
            // 防止速度太小
            if (Math.abs(speedX1) < 0.3) speedX1 = speedX1 > 0 ? 0.3 : -0.3;
            if (Math.abs(speedY1) < 0.3) speedY1 = speedY1 > 0 ? 0.3 : -0.3;
        }
    }
    
    // 更新王艳花位置
    function updateText2() {
        // 移动文本
        posX2 += speedX2;
        posY2 += speedY2;
        
        // 检查X轴边界碰撞
        if (posX2 <= 0) {
            posX2 = 0;
            speedX2 = -speedX2;
            if (!isAnimatingCollision2) {
                isAnimatingCollision2 = true;
                applyCollisionEffect(text2, 'left');
                setTimeout(() => { isAnimatingCollision2 = false; }, 300);
            }
        } else if (posX2 >= maxX2) {
            posX2 = maxX2;
            speedX2 = -speedX2;
            if (!isAnimatingCollision2) {
                isAnimatingCollision2 = true;
                applyCollisionEffect(text2, 'right');
                setTimeout(() => { isAnimatingCollision2 = false; }, 300);
            }
        }
        
        // 检查Y轴边界碰撞
        if (posY2 <= 0) {
            posY2 = 0;
            speedY2 = -speedY2;
            if (!isAnimatingCollision2) {
                isAnimatingCollision2 = true;
                applyCollisionEffect(text2, 'top');
                setTimeout(() => { isAnimatingCollision2 = false; }, 300);
            }
        } else if (posY2 >= maxY2) {
            posY2 = maxY2;
            speedY2 = -speedY2;
            if (!isAnimatingCollision2) {
                isAnimatingCollision2 = true;
                applyCollisionEffect(text2, 'bottom');
                setTimeout(() => { isAnimatingCollision2 = false; }, 300);
            }
        }
        
        // 应用新位置
        text2.style.left = `${posX2}px`;
        text2.style.top = `${posY2}px`;
        
        // 每隔一段时间轻微改变速度方向，增加随机性
        if (Math.random() < 0.01) {
            speedX2 += (Math.random() * 0.3 - 0.15);
            speedY2 += (Math.random() * 0.3 - 0.15);
            
            // 限制最大速度
            speedX2 = Math.max(-2, Math.min(2, speedX2));
            speedY2 = Math.max(-2, Math.min(2, speedY2));
            
            // 防止速度太小
            if (Math.abs(speedX2) < 0.3) speedX2 = speedX2 > 0 ? 0.3 : -0.3;
            if (Math.abs(speedY2) < 0.3) speedY2 = speedY2 > 0 ? 0.3 : -0.3;
        }
        
        // 轻微地向杨以杰方向调整速度，使轨迹相似但不完全相同
        if (Math.random() < 0.05) {
            const dx = posX1 - posX2;
            const dy = posY1 - posY2;
            
            // 非常轻微地调整方向
            speedX2 += dx * 0.0005;
            speedY2 += dy * 0.0005;
        }
    }
    
    // 动画主循环
    function animate() {
        updateText1();  // 更新杨以杰位置
        updateText2();  // 更新王艳花位置
        
        // 继续动画循环
        requestAnimationFrame(animate);
    }
    
    // 开始动画
    animate();
    
    // 当浏览器窗口调整大小时更新参数
    window.addEventListener('resize', () => {
        const newContainerRect = container.getBoundingClientRect();
        
        // 重新计算最大范围
        const newMaxX1 = newContainerRect.width - text1Rect.width;
        const newMaxY1 = newContainerRect.height - text1Rect.height;
        const newMaxX2 = newContainerRect.width - text2Rect.width;
        const newMaxY2 = newContainerRect.height - text2Rect.height;
        
        // 确保位置在有效范围内
        posX1 = Math.min(posX1, newMaxX1);
        posY1 = Math.min(posY1, newMaxY1);
        posX2 = Math.min(posX2, newMaxX2);
        posY2 = Math.min(posY2, newMaxY2);
    });
}); 