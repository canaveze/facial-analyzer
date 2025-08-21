        document.addEventListener('DOMContentLoaded', function() {
            const startBtn = document.getElementById('start-btn');
            const stopBtn = document.getElementById('stop-btn');
            const reportBtn = document.getElementById('report-btn');
            const videoFeed = document.getElementById('video-feed');
            const emotionText = document.querySelector('.emotion-text');
            const emotionIcon = document.querySelector('.emotion-icon');
            const confidenceFill = document.querySelector('.confidence-fill');
            const confidenceText = document.querySelector('.emotion-display > div:last-child');
            const historyList = document.getElementById('history-list');
            
            // Mapeamento de emoções para ícones
            const emotionIcons = {
                'feliz': '😊',
                'triste': '😢',
                'surpreso': '😲',
                'raiva': '😠',
                'neutro': '😐',
                'serio': '😶',
                'concentrado': '🤔'
            };
            
            // Cores para diferentes emoções
            const emotionColors = {
                'feliz': 'rgba(255, 215, 0, 0.8)',
                'triste': 'rgba(30, 144, 255, 0.8)',
                'surpreso': 'rgba(255, 105, 180, 0.8)',
                'raiva': 'rgba(255, 69, 0, 0.8)',
                'neutro': 'rgba(200, 200, 200, 0.8)',
                'serio': 'rgba(100, 100, 100, 0.8)',
                'concentrado': 'rgba(70, 130, 180, 0.8)'
            };
            
            let analysisInterval;
            let analysisTime = 0;
            let emotionCount = 0;
            let currentEmotion = 'neutro';
            
            // Simulação de análise de emoções (substituir por conexão real com Python)
            function simulateEmotionAnalysis() {
                const emotions = ['feliz', 'triste', 'surpreso', 'raiva', 'neutro', 'serio', 'concentrado'];
                const randomEmotion = emotions[Math.floor(Math.random() * emotions.length)];
                const randomConfidence = Math.floor(Math.random() * 40) + 60; // 60-100%
                
                updateEmotionDisplay(randomEmotion, randomConfidence);
                
                // Adicionar ao histórico a cada 5 segundos
                if (analysisTime % 5 === 0) {
                    addToHistory(randomEmotion);
                }
            }
            
            function updateEmotionDisplay(emotion, confidence) {
                emotionText.textContent = emotion.charAt(0).toUpperCase() + emotion.slice(1);
                emotionIcon.textContent = emotionIcons[emotion] || '😐';
                confidenceFill.style.width = `${confidence}%`;
                confidenceFill.style.background = emotionColors[emotion] || 'linear-gradient(90deg, #ff6b9d, #a370ff)';
                confidenceText.textContent = `${confidence}% de confiança`;
                
                // Atualizar contadores
                document.querySelector('.stat-value:first-child').textContent = ++emotionCount;
                currentEmotion = emotion;
            }
            
            function addToHistory(emotion) {
                const now = new Date();
                const timeString = now.toTimeString().split(' ')[0];
                
                const historyItem = document.createElement('div');
                historyItem.className = 'history-item';
                historyItem.innerHTML = `
                    <span class="history-emotion">${emotion.charAt(0).toUpperCase() + emotion.slice(1)}</span>
                    <span class="history-time">${timeString}</span>
                `;
                
                historyList.prepend(historyItem);
                
                // Manter apenas os 10 itens mais recentes
                if (historyList.children.length > 10) {
                    historyList.removeChild(historyList.lastChild);
                }
            }
            
            function updateAnalysisTime() {
                analysisTime++;
                document.querySelectorAll('.stat-value')[1].textContent = `${analysisTime}s`;
            }
            
            startBtn.addEventListener('click', function() {
                startBtn.disabled = true;
                stopBtn.disabled = false;
                
                // Simular início da câmera
                videoFeed.src = "https://placehold.co/600x400/2d2d5f/ffffff?text=Câmera+Ativa";
                
                // Iniciar simulação de análise
                analysisInterval = setInterval(simulateEmotionAnalysis, 2000);
                setInterval(updateAnalysisTime, 1000);
                
                // Adicionar efeito de pulso à emocão atual
                emotionIcon.classList.add('pulse');
            });
            
            stopBtn.addEventListener('click', function() {
                startBtn.disabled = false;
                stopBtn.disabled = true;
                
                // Parar análise
                clearInterval(analysisInterval);
                
                // Restaurar placeholder da câmera
                videoFeed.src = "https://placehold.co/600x400/1a1a40/ffffff?text=Câmera+Inativa";
                
                // Remover efeito de pulso
                emotionIcon.classList.remove('pulse');
            });
            
            reportBtn.addEventListener('click', function() {
                alert(`Relatório gerado!\nEmoção atual: ${currentEmotion}\nTempo de análise: ${analysisTime} segundos\nTotal de emoções detectadas: ${emotionCount}`);
            });
            
            // Simular dados iniciais
            setTimeout(() => {
                updateEmotionDisplay('neutro', 50);
            }, 500);
        });