import os
import tkinter as tk
from tkinter import scrolledtext, messagebox

import requests
import urllib.parse


def create_window():
    window = tk.Tk()
    window.title("AI İnternet Asistanı")
    window.geometry("860x560")
    window.minsize(720, 500)
    window.configure(bg="#f5fbff")

    # Üst mavi bar (navigasyon hissi için)
    top_bar = tk.Frame(window, bg="#1a73e8", height=40)
    top_bar.pack(fill=tk.X, side=tk.TOP)

    logo_label = tk.Label(
        top_bar,
        text="Answers",
        font=("Segoe UI", 14, "bold"),
        bg="#1a73e8",
        fg="white",
        padx=20,
    )
    logo_label.pack(side=tk.LEFT, pady=5)

    # Orta ana içerik
    content = tk.Frame(window, bg="#f5fbff")
    content.pack(fill=tk.BOTH, expand=True)

    # Soru başlığı
    title_label = tk.Label(
        content,
        text="Sorun ne?",
        font=("Segoe UI", 20, "bold"),
        bg="#f5fbff",
        fg="#323754",
    )
    title_label.pack(pady=(30, 10))

    # Soru giriş alanı (arama çubuğu gibi)
    search_row = tk.Frame(content, bg="#f5fbff")
    search_row.pack(pady=(0, 10))

    search_box_wrapper = tk.Frame(
        search_row,
        bg="#ffffff",
        bd=0,
        highlightthickness=1,
        highlightbackground="#d0e3ff",
    )
    search_box_wrapper.pack()

    input_box = tk.Text(
        search_box_wrapper,
        height=1,
        width=60,
        font=("Segoe UI", 11),
        bg="#ffffff",
        relief="flat",
        wrap=tk.NONE,
    )
    input_box.pack(side=tk.LEFT, padx=(10, 0), pady=6)

    ask_button = tk.Button(
        search_box_wrapper,
        text="🔍",
        font=("Segoe UI", 12, "bold"),
        bg="#1a73e8",
        fg="white",
        activebackground="#1558b3",
        activeforeground="white",
        relief="flat",
        padx=18,
        pady=4,
        cursor="hand2",
    )
    ask_button.pack(side=tk.LEFT, padx=6, pady=2)

    # Kategoriler satırı (sadece görsel amaçlı)
    categories_frame = tk.Frame(content, bg="#f5fbff")
    categories_frame.pack(pady=(10, 0), fill=tk.X)

    cat_label = tk.Label(
        categories_frame,
        text="Konulara göz at:",
        font=("Segoe UI", 10, "bold"),
        bg="#f5fbff",
        fg="#5c5f7a",
    )
    cat_label.pack(anchor="w", padx=10)

    chips_frame = tk.Frame(categories_frame, bg="#f5fbff")
    chips_frame.pack(pady=(4, 0), fill=tk.X)

    # Örnek sorular için alan (kategoriye tıklanınca doldurulacak)
    examples_frame = tk.Frame(content, bg="#f5fbff")
    examples_frame.pack(fill=tk.X, padx=40, pady=(4, 4))

    # Sonuçlar alanı
    results_wrapper = tk.Frame(content, bg="#f5fbff")
    results_wrapper.pack(fill=tk.BOTH, expand=True, padx=40, pady=(10, 20))

    results_card = tk.Frame(
        results_wrapper,
        bg="#ffffff",
        bd=0,
        highlightthickness=1,
        highlightbackground="#dde4ff",
    )
    results_card.pack(fill=tk.BOTH, expand=True)

    history = scrolledtext.ScrolledText(
        results_card,
        wrap=tk.WORD,
        state="disabled",
        font=("Segoe UI", 11),
        bg="#ffffff",
        relief="flat",
        borderwidth=0,
    )
    history.pack(fill=tk.BOTH, expand=True, padx=12, pady=10)

    return window, history, input_box, ask_button, chips_frame, examples_frame


def append_text(widget: scrolledtext.ScrolledText, prefix: str, text: str, prefix_color: str):
    widget.configure(state="normal")
    widget.insert(tk.END, prefix, (prefix_color, "bold"))
    widget.insert(tk.END, text + "\n\n")
    widget.see(tk.END)
    widget.configure(state="disabled")


def normalize_query(question: str) -> str:
    """
    Sondaki 'nedir', soru işareti vb. Türkçe kalıpları temizler.
    Örnek: 'bilgisayar nedir' -> 'bilgisayar'
    """
    q = question.strip()
    q_lower = q.lower()

    # 'nedir' kalıbına göre kırp
    for pattern in [" nedir?", " nedir ?", " nedir", " nedir ki"]:
        if pattern in q_lower:
            idx = q_lower.index(pattern)
            q = q[:idx].strip()
            q_lower = q.lower()
            break

    # Sonda soru işareti kalmışsa at
    if q.endswith("?"):
        q = q[:-1].strip()

    # Çok kelime varsa genelde ilk 2 kelime yeterli
    parts = q.split()
    if len(parts) > 2:
        q = " ".join(parts[:2])

    return q


def wiki_search(question: str):
    """
    Wikipedia üzerinden arama yapar.
    Önce Türkçe, sonuç bulunamazsa İngilizce Wikipedia'ya bakar.
    """
    headers = {
        "User-Agent": "ai-internet-asistani/1.0 (https://example.com)"
    }

    query = normalize_query(question)
    if not query:
        return None

    for lang in ["tr", "en"]:
        # 1) Önce doğrudan başlık olarak dene (ör. "Bilgisayar")
        encoded_title = urllib.parse.quote(query.replace(" ", "_"))
        direct_summary_url = f"https://{lang}.wikipedia.org/api/rest_v1/page/summary/{encoded_title}"
        try:
            r_direct = requests.get(direct_summary_url, headers=headers, timeout=10)
            if r_direct.status_code == 200:
                data_direct = r_direct.json()
                if data_direct.get("extract") and data_direct.get("type") != "disambiguation":
                    return {
                        "title": data_direct.get("title", query),
                        "summary": data_direct.get("extract"),
                        "url": data_direct.get("content_urls", {}).get("desktop", {}).get("page"),
                    }
        except Exception:
            # Sessiz geç, arama ile devam et
            pass

        # 2) Olmazsa arama API'si ile en yakın sonucu bul
        search_url = f"https://{lang}.wikipedia.org/w/api.php"
        params = {
            "action": "query",
            "list": "search",
            "srsearch": query,
            "format": "json",
            "srlimit": 5,
        }

        r = requests.get(search_url, params=params, headers=headers, timeout=10)
        r.raise_for_status()
        data = r.json()

        search_results = data.get("query", {}).get("search", [])
        if not search_results:
            continue

        # Önce başlık tam olarak eşleşeni tercih et
        lower_q = query.lower()
        best = None
        for item in search_results:
            title = item.get("title", "")
            if title.lower() == lower_q:
                best = item
                break
            if not best and lower_q in title.lower():
                best = item
        if not best:
            best = search_results[0]

        title = best.get("title", query)

        summary_url = f"https://{lang}.wikipedia.org/api/rest_v1/page/summary/{urllib.parse.quote(title.replace(' ', '_'))}"
        r2 = requests.get(summary_url, headers=headers, timeout=10)
        r2.raise_for_status()
        data2 = r2.json()

        return {
            "title": data2.get("title", title),
            "summary": data2.get("extract"),
            "url": data2.get("content_urls", {}).get("desktop", {}).get("page"),
        }

    return None


def main():
    window, history, input_box, ask_button, chips_frame, examples_frame = create_window()

    # Stil için tag'ler
    history.tag_configure("user", foreground="#1a73e8")
    history.tag_configure("assistant", foreground="#202124")
    history.tag_configure("bold", font=("Segoe UI", 11, "bold"))

    def clear_examples():
        for child in examples_frame.winfo_children():
            child.destroy()

    def show_examples(subject: str, questions: list[str]):
        clear_examples()

        header = tk.Label(
            examples_frame,
            text=f"{subject} için sık sorulanlar:",
            font=("Segoe UI", 10, "bold"),
            bg="#f5fbff",
            fg="#4a4d68",
        )
        header.pack(anchor="w", pady=(0, 4))

        for q in questions:
            row = tk.Frame(examples_frame, bg="#f5fbff")
            row.pack(fill=tk.X, pady=2)

            q_label = tk.Label(
                row,
                text=q,
                font=("Segoe UI", 10),
                bg="#f5fbff",
                fg="#33354a",
                anchor="w",
                justify="left",
                wraplength=640,
            )
            q_label.pack(side=tk.LEFT, padx=(4, 0), expand=True, fill=tk.X)
            row.original_text = q  # geri dönebilmek için
            row.expanded = False

            def toggle_answer(question=q, row_ref=row, btn=None, label_ref=q_label):
                if row_ref.expanded:
                    # Eski soru metnine dön
                    label_ref.config(text=row_ref.original_text, fg="#33354a")
                    row_ref.expanded = False
                    if btn:
                        btn.config(text="+")
                    return

                try:
                    wiki = wiki_search(question)
                    if not wiki or not wiki.get("summary"):
                        text = "Bu soru için özet bulunamadı."
                    else:
                        text = f"Soru: {question}\n\n{wiki['summary']}\n\nKaynak: {wiki['url']}"
                except Exception as e:
                    text = f"İnternet hatası: {e}"

                label_ref.config(text=text, fg="#555770")
                row_ref.expanded = True
                if btn:
                    btn.config(text="-")

            plus_btn = tk.Button(
                row,
                text="+",
                width=2,
                font=("Segoe UI", 10, "bold"),
                bg="#ffffff",
                fg="#1a73e8",
                relief="flat",
                cursor="hand2",
            )
            plus_btn.pack(side=tk.RIGHT, padx=(4, 0))
            plus_btn.config(command=lambda b=plus_btn, question=q, r=row, lbl=q_label: toggle_answer(question, r, b, lbl))

            # Soruya tıklayınca input'a kopyala
            def fill_input(event, question=q):
                input_box.delete("1.0", tk.END)
                input_box.insert(tk.END, question)
                input_box.focus_set()

            q_label.bind("<Button-1>", fill_input)

    SUBJECT_EXAMPLES = {
        "Matematik": [
            "İkinci dereceden denklem nasıl çözülür?",
            "Pi sayısı nedir?",
            "Trigonometri nedir?",
            "Olasılık hesabı nasıl yapılır?",
        ],
        "Bilim": [
            "Atom nedir?",
            "Fotosentez nasıl gerçekleşir?",
            "Newton'un hareket yasaları nelerdir?",
            "Kara delik nedir?",
        ],
        "Tarih": [
            "Sanayi Devrimi nedir?",
            "Osmanlı İmparatorluğu ne zaman kuruldu?",
            "Fransız İhtilali nedir?",
            "İpek Yolu neden önemlidir?",
        ],
        "İş Dünyası": [
            "Girişimcilik nedir?",
            "Pazarlama karması nelerdir?",
            "SWOT analizi nedir?",
            "Liderlik nedir?",
        ],
        "Teknoloji": [
            "Yapay zeka nedir?",
            "İnternet nasıl çalışır?",
            "İşletim sistemi nedir?",
            "Bulut bilişim nedir?",
        ],
        "Spor": [
            "Ofsayt nedir?",
            "Basketbolda üçlük çizgisi kaç metredir?",
            "Maraton kaç kilometredir?",
            "VO2 max nedir?",
        ],
    }

    SUBJECT_COLORS = {
        "Matematik": "#ff6b6b",
        "Bilim": "#4dabf7",
        "Tarih": "#845ef7",
        "İş Dünyası": "#fcc419",
        "Teknoloji": "#15aabf",
        "Spor": "#51cf66",
    }

    # Kategori chip'lerini oluştur
    for name in SUBJECT_EXAMPLES.keys():
        color = SUBJECT_COLORS.get(name, "#4dabf7")
        chip = tk.Frame(chips_frame, bg="#ffffff", bd=0, highlightthickness=1, highlightbackground="#e0e7ff")
        chip.pack(side=tk.LEFT, padx=4, pady=2)

        dot = tk.Canvas(chip, width=14, height=14, bg="#ffffff", highlightthickness=0)
        dot.pack(side=tk.LEFT, padx=(6, 4), pady=4)
        dot.create_oval(2, 2, 12, 12, fill=color, outline=color)

        lbl = tk.Label(
            chip,
            text=name,
            font=("Segoe UI", 9),
            bg="#ffffff",
            fg="#3c3f55",
        )
        lbl.pack(side=tk.LEFT, padx=(0, 6))

        def on_chip_click(event, subject=name):
            questions = SUBJECT_EXAMPLES.get(subject, [])
            show_examples(subject, questions)

        chip.bind("<Button-1>", on_chip_click)
        lbl.bind("<Button-1>", on_chip_click)
        dot.bind("<Button-1>", on_chip_click)

    def on_ask(event=None):
        question = input_box.get("1.0", tk.END).strip()
        if not question:
            return

        input_box.delete("1.0", tk.END)
        ask_button.config(state="disabled", text="Bekle...")

        append_text(history, "Sen: ", question, "user")

        window.after(100, lambda: call_api(question))

    def call_api(question: str):
        try:
            wiki = wiki_search(question)
            if not wiki or not wiki.get("summary"):
                answer = "Uygun bir sonuç bulunamadı."
            else:
                answer = f"{wiki['summary']}\n\nKaynak: {wiki['url']}"
        except Exception as e:
            answer = f"İnternet aramasında bir hata oluştu: {e}"

        append_text(history, "Asistan: ", answer, "assistant")
        ask_button.config(state="normal", text="Sor")

    ask_button.config(command=on_ask)
    window.bind("<Return>", lambda event: on_enter(event, input_box, on_ask))

    window.mainloop()


def on_enter(event, input_box: tk.Text, callback):
    # Shift+Enter ile yeni satır, tek Enter ile gönder
    if event.state & 0x0001:  # Shift tuşu basılı
        return
    callback()
    return "break"


if __name__ == "__main__":
    main()

