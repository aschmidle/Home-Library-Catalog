# Home-Library-Catalog
A library interface that allows users to import books and locate them via a simple search.

This looks like a solid start to a library management tool! I've put together a clean, professional `README.md` for you. It covers the setup, the features you've built, and how the data is handled.

---

# Schmidle Library Catalog System

A lightweight Python application for managing and searching a library book inventory. This tool uses a graphical user interface (GUI) to allow users to catalog new books and search through existing entries efficiently.

## 🚀 Features

* **GUI Interface:** Built with `tkinter` for a simple, user-friendly desktop experience.
* **Persistent Storage:** Automatically saves and loads data from a `library_data.json` file, ensuring your data isn't lost when the app closes.
* **Add Books:** Quickly input the Title, Author, Genre, and Call Number.
* **Search Functionality:** Filter through the inventory by any field (Title, Author, etc.) using the built-in search bar.
* **Pre-loaded Data:** Comes with a small sample of books for first-time users.

---

## 🛠️ Prerequisites

To run this application, you need to have **Python 3.x** installed. The `tkinter` library is usually included with standard Python installations.

---

## 📥 Installation & Usage

1. **Clone or Copy the Code:** Save the script as `library_app.py`.
2. **Run the Application:**
```bash
python library_app.py

```


3. **Managing Data:**
* Fill out the text fields and click **Add Book** to save a new entry.
* Enter a keyword in the **Search** box to find specific books.
* The data is stored in `library_data.json` in the same directory as the script.



---

## 📂 Data Structure

The application stores books as JSON objects. A typical entry looks like this:

```json
{
    "Title": "Python Crash Course",
    "Author": "Mathes",
    "Genre": "Nonfiction",
    "Call Number": "005.133 MAT"
}

```

---

## 📝 Note

> [!TIP]
> If you manually edit the `library_data.json` file, ensure you maintain the correct JSON formatting (brackets and commas) so the application can load it successfully on the next launch.

---

Would you like me to help you add a **Delete** function or a **View All** button to the interface to round out the features?
