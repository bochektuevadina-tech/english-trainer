import streamlit as st
import random
import re

# --- НАСТРОЙКИ СТРАНИЦЫ ---
st.set_page_config(page_title="Dina's Pro English", page_icon="🎓")

# --- СЛОВАРЬ (Ключи - это правильные ответы) ---
# Я оставил '/' как разделитель для программы, чтобы она знала, где два слова.
vocab_data = {
    "closed": "закрытый / (открытый)",
    "cold / cool": "холодный / прохладный",
    "comfortable / convenient": "удобный, уютный",
    "dangerous": "опасный",
    "safe": "безопасный",
    "reliable": "надежный",
    "delicious / tasty": "очень вкусный",
    "early": "рано, ранний",
    "late": "поздний (опаздывать)",
    "exciting": "волнующий, захватывающий",
    "excited": "взволнованный (человек)",
    "famous": "знаменитый",
    "patient": "терпеливый",
    "ready": "готовый",
    "noisy / loud": "шумный, громкий",
    "quiet": "тихий, спокойный"
}


# --- ВСПОМОГАТЕЛЬНЫЕ ФУНКЦИИ ---
def normalize_text(text):
    """
    Превращает текст в набор слов, игнорируя запятые, пробелы и регистр.
    Пример: "Cold, cool" -> {'cold', 'cool'}
    """
    # 1. В нижний регистр
    text = text.lower()
    # 2. Заменяем любые знаки препинания на пробелы
    text = re.sub(r'[^\w\s]', ' ', text)
    # 3. Разбиваем по пробелам и убираем пустышки
    words = set(text.split())
    return words


def restart_game():
    st.session_state.remaining_words = list(vocab_data.keys())
    st.session_state.score = 0.0  # Теперь float (дробное число)
    st.session_state.total_questions = len(vocab_data)
    if st.session_state.remaining_words:
        st.session_state.current_word_key = random.choice(st.session_state.remaining_words)
    st.session_state.result_type = None  # "full", "half", "wrong"
    st.session_state.missing_words = []  # Какие слова забыли
    st.session_state.game_over = False
    st.session_state.user_input = ""


def check_answer():
    # 1. Получаем правильные слова из ключа (например "cold / cool" -> {'cold', 'cool'})
    correct_words_set = normalize_text(st.session_state.current_word_key)

    # 2. Получаем слова пользователя
    user_words_set = normalize_text(st.session_state.user_input)

    # 3. Ищем совпадения (пересечение множеств)
    # found_words - это слова, которые есть И у тебя, И в правильном ответе
    found_words = user_words_set.intersection(correct_words_set)

    matches = len(found_words)
    total_required = len(correct_words_set)

    # 4. Логика начисления баллов
    if matches == total_required:
        # Все слова названы
        st.session_state.result_type = "full"
        st.session_state.score += 1.0
    elif matches > 0:
        # Названа часть слов
        st.session_state.result_type = "half"
        # Вычисляем пропущенные слова для подсказки
        st.session_state.missing_words = list(correct_words_set - user_words_set)
        # Добавляем 0.5 балла
        st.session_state.score += 0.5
    else:
        # Ничего не совпало
        st.session_state.result_type = "wrong"


def next_word():
    # Удаляем текущее слово
    if st.session_state.current_word_key in st.session_state.remaining_words:
        st.session_state.remaining_words.remove(st.session_state.current_word_key)

    if not st.session_state.remaining_words:
        st.session_state.game_over = True
    else:
        st.session_state.current_word_key = random.choice(st.session_state.remaining_words)
        st.session_state.result_type = None
        st.session_state.user_input = ""


# --- ГЛАВНАЯ ФУНКЦИЯ ---
def main():
    if 'remaining_words' not in st.session_state:
        restart_game()

    # === ЭКРАН ФИНАЛА ===
    if st.session_state.game_over:
        st.balloons()
        st.title("🎉 ТЕСТ ОКОНЧЕН!")

        score = st.session_state.score
        total = float(st.session_state.total_questions)
        percent = int((score / total) * 100)

        st.metric(label="Результат", value=f"{score} / {total}", delta=f"{percent}%")

        if percent == 100:
            st.success("Perfect! Ты настоящий переводчик! 🌟")
        elif percent >= 50:
            st.info("Хорошо, но были неточности. 👍")
        else:
            st.warning("Надо подучить слова с двойным переводом. 📖")

        if st.button("🔄 Начать заново"):
            restart_game()
            st.rerun()
        return

    # === ЭКРАН ВОПРОСА ===
    st.title("English Quiz")

    # Прогресс
    left = len(st.session_state.remaining_words)
    done = st.session_state.total_questions - left + 1
    st.caption(f"Вопрос {done} из {st.session_state.total_questions} | Текущий счет: {st.session_state.score}")
    st.progress((done - 1) / st.session_state.total_questions)

    # Задание
    cur_key = st.session_state.current_word_key
    russian_translation = vocab_data[cur_key]

    st.markdown(f"### Переведи: {russian_translation}")

    # Подсказка, сколько слов требуется
    req_count = len(normalize_text(cur_key))
    if req_count > 1:
        st.caption(f"⚠️ Требуется ввести синонимов: **{req_count}** (через запятую или пробел)")

    # Форма ввода
    with st.form(key='my_form'):
        st.text_input("На английском:", key="user_input")
        submitted = st.form_submit_button("Проверить 🚀")

    if submitted:
        check_answer()

    # === РЕЗУЛЬТАТ ПРОВЕРКИ ===
    if st.session_state.result_type == "full":
        st.success(f"✅ Идеально! (+1 балл)")
        st.button("Дальше ➡️", on_click=next_word)

    elif st.session_state.result_type == "half":
        st.warning(f"⚠️ Частично верно (+0.5 балла).")
        st.write(f"Ты забыла слово: **{', '.join(st.session_state.missing_words)}**")
        st.button("Дальше ➡️", on_click=next_word)

    elif st.session_state.result_type == "wrong":
        st.error(f"❌ Неверно.")
        st.write(f"Правильный ответ: **{cur_key.replace('/', ', ')}**")
        st.button("Дальше ➡️", on_click=next_word)


if __name__ == "__main__":
    main()