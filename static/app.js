// cam-control Frontend Script
let commands = [];
let selectedIdx = null;
const commandsUl = document.getElementById('commands');
const textarea = document.getElementById('command-edit');
const outputDiv = document.getElementById('output');
const newCmdInput = document.getElementById('new-command');
const newNameInput = document.getElementById('new-name');

function renderCommands() {
    commandsUl.innerHTML = '';
    commands.forEach((cmd, idx) => {
        const li = document.createElement('li');
        li.setAttribute('draggable', 'true');
        li.ondragstart = (e) => {
            e.dataTransfer.effectAllowed = 'move';
            e.dataTransfer.setData('text/plain', idx);
            li.classList.add('dragging');
        };
        li.ondragend = () => li.classList.remove('dragging');
        li.ondragover = (e) => { e.preventDefault(); li.classList.add('dragover'); };
        li.ondragleave = () => li.classList.remove('dragover');
        li.ondrop = (e) => {
            e.preventDefault();
            li.classList.remove('dragover');
            const from = parseInt(e.dataTransfer.getData('text/plain'));
            if (from !== idx) moveCommand(from, idx);
        };
        // Drag handle (drei Punkte)
        const handle = document.createElement('span');
        handle.className = 'drag-handle';
        handle.innerHTML = '&#8942;';
        handle.title = 'Verschieben';
        handle.style.cursor = 'grab';
        handle.style.marginRight = '0.5em';
        li.appendChild(handle);
        // Name (editable)
        if (idx === selectedIdx) {
            const nameInput = document.createElement('input');
            nameInput.value = cmd.name;
            nameInput.className = 'rename';
            nameInput.onchange = () => renameCommand(idx, nameInput.value);
            li.appendChild(nameInput);
        } else {
            const nameSpan = document.createElement('span');
            nameSpan.textContent = cmd.name || '(kein Name)';
            nameSpan.style.cursor = 'pointer';
            nameSpan.onclick = () => selectCommand(idx);
            if (idx === selectedIdx) nameSpan.style.fontWeight = 'bold';
            li.appendChild(nameSpan);
        }
        // Delete nur bei Auswahl
        if (idx === selectedIdx) {
            const delBtn = document.createElement('button');
            delBtn.textContent = '✕';
            delBtn.title = 'Löschen';
            delBtn.className = 'delete';
            delBtn.onclick = (e) => { e.stopPropagation(); deleteCommand(idx); };
            li.appendChild(delBtn);
        }
        commandsUl.appendChild(li);
    });
}

function fetchCommands() {
    fetch('/commands').then(r => r.json()).then(cmds => {
        commands = cmds;
        renderCommands();
        if (selectedIdx === null && commands.length > 0) selectCommand(0);
        if (selectedIdx !== null && selectedIdx >= commands.length) selectedIdx = null;
    });
}

function selectCommand(idx) {
    selectedIdx = idx;
    textarea.value = commands[idx].command;
    renderCommands();
}

function addCommand() {
    const cmd = newCmdInput.value.trim();
    const name = newNameInput.value.trim() || 'Befehl';
    if (!cmd) return;
    fetch('/commands', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ name, command: cmd })
    }).then(() => {
        newCmdInput.value = '';
        newNameInput.value = '';
        fetchCommands();
    });
}

function deleteCommand(idx) {
    fetch('/commands/' + idx, { method: 'DELETE' })
        .then(() => {
            if (selectedIdx === idx) selectedIdx = null;
            fetchCommands();
        });
}

function renameCommand(idx, newName) {
    fetch('/commands/' + idx, {
        method: 'PUT',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ name: newName })
    }).then(fetchCommands);
}

function moveCommand(from, to) {
    fetch('/commands/move', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ from, to })
    }).then(fetchCommands);
}

function runCommand() {
    const cmd = textarea.value;
    outputDiv.textContent = 'Wird ausgeführt...';
    fetch('/run', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ command: cmd })
    })
    .then(r => r.json())
    .then(data => {
        outputDiv.textContent = data.output;
        outputDiv.style.color = data.success ? '#0f0' : 'red';
    });
    // Optional: Befehl im Backend aktualisieren, falls geändert
    if (selectedIdx !== null) {
        fetch('/commands/' + selectedIdx, {
            method: 'PUT',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ command: cmd })
        }).then(fetchCommands);
    }
}

document.addEventListener('DOMContentLoaded', fetchCommands);
