from flask import Flask, render_template, Response, jsonify
import cv2
import numpy as np
from datetime import datetime
import json
import time

app = Flask(__name__)

class AnalisadorEmocoesSimples:
    def __init__(self):
        # Carregar classificador Haar Cascade para detecção facial
        self.face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
        self.eye_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_eye.xml')
        self.smile_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_smile.xml')
        
        self.historico_emocoes = []
        self.contador_frames = 0
        self.emocao_atual = "neutro"
        
    def detectar_features(self, frame, roi):
        """Detecta olhos e sorriso na região do rosto"""
        x, y, w, h = roi
        roi_gray = frame[y:y+h, x:x+w]
        
        features = {
            'olhos': [],
            'sorriso': [],
            'olhos_abertos': False,
            'sorriso_detectado': False
        }
        
        # Detectar olhos
        olhos = self.eye_cascade.detectMultiScale(roi_gray, 1.1, 5)
        features['olhos'] = olhos
        features['olhos_abertos'] = len(olhos) >= 2
        
        # Detectar sorriso
        sorrisos = self.smile_cascade.detectMultiScale(roi_gray, 1.8, 20)
        features['sorriso'] = sorrisos
        features['sorriso_detectado'] = len(sorrisos) > 0
        
        return features
    
    def analisar_expressao(self, features, roi):
        """Analisa a expressão facial baseada nas features detectadas"""
        x, y, w, h = roi
        
        # Métricas simples baseadas na detecção
        tem_olhos = features['olhos_abertos']
        tem_sorriso = features['sorriso_detectado']
        quantidade_olhos = len(features['olhos'])
        
        # Lógica de detecção de emoções
        if tem_sorriso and tem_olhos:
            return "feliz", 0.8
        elif tem_sorriso:
            return "feliz", 0.6
        elif not tem_olhos and quantidade_olhos == 0:
            return "serio", 0.7
        elif quantidade_olhos == 1:
            return "concentrado", 0.5
        else:
            return "neutro", 0.5
    
    def adicionar_ao_historico(self, emocao, confianca):
        """Adiciona emoção ao histórico"""
        timestamp = datetime.now()
        self.historico_emocoes.append({
            'emocao': emocao,
            'confianca': confianca,
            'timestamp': timestamp,
            'frame': self.contador_frames
        })
    
    def gerar_relatorio(self):
        """Gera relatório das emoções detectadas"""
        if not self.historico_emocoes:
            return "Nenhuma emoção detectada ainda."
        
        contagem = {}
        for entry in self.historico_emocoes:
            emocao = entry['emocao']
            contagem[emocao] = contagem.get(emocao, 0) + 1
        
        total = len(self.historico_emocoes)
        relatorio = "=== RELATÓRIO DE EMOÇÕES ===\n\n"
        
        for emocao, count in contagem.items():
            porcentagem = (count / total) * 100
            relatorio += f"{emocao.upper()}: {porcentagem:.1f}%\n"
        
        relatorio += f"\nTotal de análises: {total}"
        return relatorio
    
    def desenhar_resultados(self, frame, roi, features, emocao, confianca):
        """Desenha os resultados no frame"""
        x, y, w, h = roi
        
        # Desenhar retângulo ao redor do rosto
        cv2.rectangle(frame, (x, y), (x+w, y+h), (0, 255, 0), 2)
        
        # Desenhar retângulos ao redor dos olhos
        for (ex, ey, ew, eh) in features['olhos']:
            cv2.rectangle(frame, (x+ex, y+ey), (x+ex+ew, y+ey+eh), (255, 0, 0), 2)
        
        # Desenhar retângulo ao redor do sorriso
        for (sx, sy, sw, sh) in features['sorriso']:
            cv2.rectangle(frame, (x+sx, y+sy), (x+sx+sw, y+sy+sh), (0, 0, 255), 2)
        
        # Exibir emoção detectada
        texto = f"{emocao.upper()} ({confianca*100:.1f}%)"
        cv2.putText(frame, texto, (x, y-10), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
        
        # Exibir informações adicionais
        info_text = f"Olhos: {len(features['olhos'])} | Sorriso: {len(features['sorriso'])}"
        cv2.putText(frame, info_text, (x, y+h+20), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
        
        return frame
    
    def processar_frame(self, frame):
        """Processa um frame da câmera"""
        self.contador_frames += 1
        
        # Converter para escala de cinza
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        
        # Detectar rostos
        faces = self.face_cascade.detectMultiScale(gray, 1.3, 5)
        
        for (x, y, w, h) in faces:
            # Detectar features faciais
            features = self.detectar_features(gray, (x, y, w, h))
            
            # Analisar expressão
            emocao, confianca = self.analisar_expressao(features, (x, y, w, h))
            self.emocao_atual = emocao
            
            # Adicionar ao histórico a cada 10 frames
            if self.contador_frames % 10 == 0:
                self.adicionar_ao_historico(emocao, confianca)
            
            # Desenhar resultados
            frame = self.desenhar_resultados(frame, (x, y, w, h), features, emocao, confianca)
        
        # Adicionar contador de frames na tela
        cv2.putText(frame, f"Frame: {self.contador_frames}", (10, 30),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
        
        # Adicionar instruções
        cv2.putText(frame, "Pressione 'Q' para sair, 'R' para relatorio", (10, 60),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
        
        return frame
    
    def iniciar_analise(self):
        """Inicia a análise em tempo real"""
        cap = cv2.VideoCapture(0)
        
        if not cap.isOpened():
            print("Erro: Não foi possível acessar a câmera.")
            return
        
        print("=== ANALISADOR DE EMOÇÕES FACIAIS ===")
        print("Instruções:")
        print("- Posicione seu rosto frente à câmera")
        print("- Sorria para detectar felicidade")
        print("- Pressione 'R' para ver relatório")
        print("- Pressione 'Q' para sair")
        print("\nIniciando análise...")
        
        try:
            while True:
                ret, frame = cap.read()
                if not ret:
                    print("Erro ao capturar frame.")
                    break
                
                # Espelhar o frame para experiência mais natural
                frame = cv2.flip(frame, 1)
                
                # Processar frame
                frame_processado = self.processar_frame(frame)
                
                # Exibir frame
                cv2.imshow('Analisador de Emoções', frame_processado)
                
                # Verificar teclas pressionadas
                key = cv2.waitKey(1) & 0xFF
                if key == ord('q') or key == ord('Q'):
                    break
                elif key == ord('r') or key == ord('R'):
                    print("\n" + "="*40)
                    print(self.gerar_relatorio())
                    print("="*40)
                
        finally:
            cap.release()
            cv2.destroyAllWindows()
            
            # Gerar relatório final
            print("\n" + "="*50)
            print("RELATÓRIO FINAL")
            print("="*50)
            print(self.gerar_relatorio())
            
            # Salvar dados
            self.salvar_dados()
    
    def salvar_dados(self):
        """Salva os dados em arquivo JSON"""
        dados = {
            'data_analise': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'total_frames': self.contador_frames,
            'emocao_final': self.emocao_atual,
            'historico': [
                {
                    'emocao': entry['emocao'],
                    'confianca': entry['confianca'],
                    'timestamp': entry['timestamp'].strftime('%H:%M:%S'),
                    'frame': entry['frame']
                }
                for entry in self.historico_emocoes
            ]
        }
        
        with open('analise_emocoes.json', 'w', encoding='utf-8') as f:
            json.dump(dados, f, indent=2, ensure_ascii=False)
        
        print(f"\nDados salvos em 'analise_emocoes.json'")
        print(f"Emoção predominante: {self.emocao_atual.upper()}")

        def verificar_dependencias():
            """Verifica se todas as dependências estão disponíveis"""
            try:
                import cv2
                print("✅ OpenCV instalado corretamente")
                return True
            except ImportError:
                print("❌ OpenCV não está instalado")
                return False

        if __name__ == "__main__":
            print("Verificando dependências...")
            
            if verificar_dependencias():
                print("\nIniciando analisador de emoções...")
                analisador = AnalisadorEmocoesSimples()
                analisador.iniciar_analise()
            else:
                print("\nInstalando dependências necessárias...")
                print("Execute: pip install opencv-python numpy")
                print("Depois execute este script novamente.")

        @app.route('/')
        def index():
            return render_template('index.html')  # Salve o HTML acima como template/index.html

        @app.route('/video_feed')
        def video_feed():
            # Esta função deve retornar os frames da câmera
            def generate():
                # Implementar a geração de frames aqui
                pass
            return Response(generate(), mimetype='multipart/x-mixed-replace; boundary=frame')

        @app.route('/start_analysis')
        def start_analysis():
            # Iniciar análise
            return jsonify({"status": "started"})

        @app.route('/stop_analysis')
        def stop_analysis():
            # Parar análise
            return jsonify({"status": "stopped"})

        @app.route('/get_emotion_data')
        def get_emotion_data():
            # Retornar dados atuais da emoção
            return jsonify({
                "emotion": "feliz",
                "confidence": 85,
                "history": []  # Histórico de emoções
            })

        if __name__ == '__main__':
            app.run(debug=True)