def main(camera=0):
    import cv2
    import math
    import time
    import mediapipe as mp

    # 1. Инициализация модуля MediaPipe Hands
    mp_hands = mp.solutions.hands
    mp_drawing = mp.solutions.drawing_utils
    mp_drawing_styles = mp.solutions.drawing_styles

    hands = mp_hands.Hands(
        static_image_mode=False,
        max_num_hands=2,
        min_detection_confidence=0.6,
        min_tracking_confidence=0.5,
        model_complexity=0  # 0 — минимальная задержка, 1 — выше точность
    )

    # 2. Инициализация камеры через системный видеобэкенд

    cap = None
    try:
        cap = cv2.VideoCapture(camera)
        if not cap.isOpened():
            raise RuntimeError(f"Camera {camera} unavailable")
        cap.set(cv2.CAP_PROP_FOURCC, cv2.VideoWriter_fourcc(*'MJPG'))
        cap.set(cv2.CAP_PROP_FPS, 30)
        cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
        cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
        # Принудительный кодек MJPG и целевая частота 30/60 кадров


        # Переменные для сглаживания FPS (EMA фильтр)
        prev_time = time.perf_counter()
        smooth_fps = 30.0
        alpha = 0.08  # Коэффициент сглаживания показаний

        print("Трекинг запущен. Нажмите 'q' для выхода.")

        while cap.isOpened():
            success, frame = cap.read()
            if not success:
                print("Ошибка: не удалось прочитать кадр с камеры.")
                break

            # Зеркалим изображение для естественного восприятия движений
            frame = cv2.flip(frame, 1)
            h, w, _ = frame.shape

            # Перевод кадра в RGB для инференса
            rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

            # Замер задержки нейросети
            t_start = time.perf_counter()
            results = hands.process(rgb_frame)
            latency_ms = (time.perf_counter() - t_start) * 1000

            hands_count = 0
            if results.multi_hand_landmarks and results.multi_handedness:
                hands_count = len(results.multi_hand_landmarks)

                for hand_landmarks, handedness in zip(results.multi_hand_landmarks, results.multi_handedness):
                    label = handedness.classification[0].label  # 'Left' или 'Right'

                    # Отрисовка скелета руки
                    mp_drawing.draw_landmarks(
                        frame,
                        hand_landmarks,
                        mp_hands.HAND_CONNECTIONS,
                        mp_drawing_styles.get_default_hand_landmarks_style(),
                        mp_drawing_styles.get_default_hand_connections_style()
                    )

                    # Базовая VR-эмуляция триггера: замер дистанции Pinch (щипок)
                    # Точка 4: кончик большого пальца, Точка 8: кончик указательного
                    thumb_tip = hand_landmarks.landmark[4]
                    index_tip = hand_landmarks.landmark[8]

                    tx, ty = int(thumb_tip.x * w), int(thumb_tip.y * h)
                    ix, iy = int(index_tip.x * w), int(index_tip.y * h)

                    pinch_distance = math.hypot(tx - ix, ty - iy)
                    is_pinched = pinch_distance < 30  # Порог сжатия в пикселях

                    # Визуализация триггера хвата
                    wrist = hand_landmarks.landmark[0]
                    wx, wy = int(wrist.x * w), int(wrist.y * h)
                    state_text = f"{label}: {'TRIGGER ON' if is_pinched else 'IDLE'}"
                    color = (0, 0, 255) if is_pinched else (255, 255, 255)
                    cv2.putText(frame, state_text, (wx - 40, wy + 25),
                                cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 2)

            # Расчет сглаженного FPS через экспоненциальное среднее
            curr_time = time.perf_counter()
            delta = curr_time - prev_time
            prev_time = curr_time

            if delta > 0:
                instant_fps = 1.0 / delta
                smooth_fps = (alpha * instant_fps) + ((1.0 - alpha) * smooth_fps)

            # Вывод телеметрии
            cv2.putText(frame, f"FPS: {smooth_fps:.1f}", (15, 30),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
            cv2.putText(frame, f"Latency: {latency_ms:.1f} ms", (15, 60),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 255), 2)
            cv2.putText(frame, f"Hands: {hands_count}", (15, 90),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 150, 0), 2)

            cv2.imshow("VR Hand Tracking Test", frame)

            if cv2.waitKey(1) & 0xFF == ord('q'):
                break


    finally:
        if cap is not None:
            cap.release()
        hands.close()
        cv2.destroyAllWindows()


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--camera", type=int, default=0)
    main(parser.parse_args().camera)
