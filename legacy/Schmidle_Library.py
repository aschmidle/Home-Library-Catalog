import json
import os
import tkinter as tk
from tkinter import messagebox


FILE_NAME = "library_data.json"

if os.path.exists(FILE_NAME):
    with open(FILE_NAME, "r") as file:
        book_inventory = json.load(file)
else:
    book_inventory = [
        {"Title": "Python Crash Course", "Author": "Mathes", "Genre": "Nonfiction", "Call Number": "005.133 MAT"},
        {"Title": "Ultimate Speed Secrets", "Author": "Bentley", "Genre": "Nonfiction", "Call Number": "629.28 BEN"},
        {"Title": "The Bogleheads' Guide To Investing", "Author": "Lindauer", "Genre": "Nonfiction", "Call Number": "332.024 LIND"},
        {"Title": "The Great Gatsby", "Author": "Fitzgerald", "Genre": "Fiction", "Call Number": "FIC FIT"},
    ]

def add_book():
    title = title_entry.get()
    author = author_entry.get()
    genre = genre_entry.get()
    call_number = call_number_entry.get()
    
    if title and author and genre and call_number:
        book = {
            "Title": title,
            "Author": author,
            "Genre": genre,
            "Call Number": call_number
        }
        book_inventory.append(book)
        messagebox.showinfo("Success", f"Book '{title}' added to inventory.")
        title_entry.delete(0, tk.END)
        author_entry.delete(0, tk.END)
        genre_entry.delete(0, tk.END)
        call_number_entry.delete(0, tk.END)
    else:
        messagebox.showwarning("Input Error", "Please fill in all fields.")
    with open(FILE_NAME, "w") as f:
        json.dump(book_inventory, f, indent=4)
    messagebox.showinfo("Success", "Book inventory saved to file.")
    print(book_inventory)

root = tk.Tk() 
root.title("Schmidle Library Catalog Input")
root.geometry("400x250")

tk.Label(root, text="Title:").grid(row=0, column=0)
title_entry = tk.Entry(root)
title_entry.grid(row=0, column=1)

tk.Label(root, text="Author:").grid(row=1, column=0)
author_entry = tk.Entry(root)
author_entry.grid(row=1, column=1)

tk.Label(root, text="Genre:").grid(row=2, column=0)
genre_entry = tk.Entry(root)
genre_entry.grid(row=2, column=1)

tk.Label(root, text="Call Number:").grid(row=3, column=0)
call_number_entry = tk.Entry(root)
call_number_entry.grid(row=3, column=1)

add_button = tk.Button(root, text="Add Book", command=add_book)
add_button.grid(row=4, column=0, columnspan=2, pady=10)


def search_books():
    query = search_entry.get().lower()
    results = []

    for book in book_inventory:
        if (query in book['Title'].lower() or 
            query in book['Author'].lower() or
            query in book['Genre'].lower() or
            query in book['Call Number'].lower()):
            results.append(book)
    if results:
        messagebox.showinfo("Search Results", "\n" .join(results))
    else:
        messagebox.showwarning("No Match", "No books found matching your search criteria.")

tk.Label(root, text="Search:").grid(row=5, column=0)
search_entry = tk.Entry(root)
search_entry.grid(row=5, column=1)
search_button = tk.Button(root, text="Search", command=search_books).grid(row=5, column=2)

root.mainloop()

""""
for genre_type in book_inventory:
    if genre_type['Genre'] == 'Nonfiction':
        print(f"Title: {genre_type['Title']}, is a nonfiction book by {genre_type['Author']}.")
    elif genre_type['Genre'] == 'Fiction':
        print(f"Title: {genre_type['Title']}, is a fiction book by {genre_type['Author']}.")
    else:
        print(f"Sorry, we don't have information about that geenre")

print(f"Title: {book['Title']}, Author: {book['Author']}, Genre: {book['Genre']}, Call Number: {book['Call Number']}")
"""