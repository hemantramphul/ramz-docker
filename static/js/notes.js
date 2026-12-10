// Send a request to the API in crud.py, then show the notes again
async function send(method, url, text) {
  await fetch(url, {
    method: method,
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ text: text }),
  });
  showNotes();
}

// READ: get all notes and show one line for each
async function showNotes() {
  const response = await fetch("/notes");
  const notes = await response.json();
  const list = document.getElementById("notes");
  list.innerHTML = "";
  for (const note of notes) {
    const text = document.createElement("input");
    text.value = note.text;

    // UPDATE: change the text, then press Save
    const save = document.createElement("button");
    save.textContent = "Save";
    save.onclick = () => send("PUT", "/notes/" + note.id, text.value);

    // DELETE: remove the note
    const remove = document.createElement("button");
    remove.textContent = "Delete";
    remove.onclick = () => send("DELETE", "/notes/" + note.id);

    const item = document.createElement("li");
    item.append(text, save, remove);
    list.append(item);
  }
}

// CREATE: add the new note, then empty the box
document.getElementById("add-form").onsubmit = (event) => {
  event.preventDefault();
  const input = document.getElementById("add-text");
  send("POST", "/notes", input.value);
  input.value = "";
};

showNotes();
