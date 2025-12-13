document.addEventListener('DOMContentLoaded', function () {

    const dropZone = document.getElementById('dropZone');
    const fileInput = document.getElementById('fileInput');
    const previewContainer = document.getElementById('previewContainer');

    // Acumulador global
    let dataTransfer = new DataTransfer();

    // Click abre selector
    dropZone.addEventListener('click', () => fileInput.click());

    // Selección desde explorador
    fileInput.addEventListener('change', function (e) {
        addFiles(e.target.files);
        
    });

    // Drag over
    dropZone.addEventListener('dragover', e => {
        e.preventDefault();
        dropZone.classList.add('dragover');
    });

    dropZone.addEventListener('dragleave', () => {
        dropZone.classList.remove('dragover');
    });

    // Drop
    dropZone.addEventListener('drop', e => {
        e.preventDefault();
        dropZone.classList.remove('dragover');
        addFiles(e.dataTransfer.files);
    });

    /* ===============================
       FUNCIONES
    =============================== */

    function addFiles(files) {
        for (const file of files) {

            // Evitar duplicados por nombre + tamaño
            if ([...dataTransfer.files].some(f => f.name === file.name && f.size === file.size)) {
                continue;
            }

            // Validar tipos permitidos
            if (!isAllowedFile(file)) {
                alert(`Archivo no permitido: ${file.name}`);
                continue;
            }

            dataTransfer.items.add(file);
            renderPreview(file);
        }

        fileInput.files = dataTransfer.files;
    }

    function isAllowedFile(file) {
        const allowedTypes = [
            'image/png',
            'image/jpeg',
            'image/jpg',
            'image/gif',
            'application/pdf',
            'video/mp4',
            'video/webm',
            'video/quicktime'
        ];
        return allowedTypes.includes(file.type);
    }

    function renderPreview(file) {
        const item = document.createElement('div');
        item.className = 'preview-item card p-2 position-relative';

        let previewContent = '';

        // Imagen
        if (file.type.startsWith('image/')) {
            const imgURL = URL.createObjectURL(file);
            previewContent = `
                <img src="${imgURL}" 
                     style="width:100%; height:150px; object-fit:cover;" 
                     class="rounded">
            `;
        }
        // PDF
        else if (file.type === 'application/pdf') {
            previewContent = `
                <div class="text-center py-4">
                    <i class="bi bi-file-earmark-pdf text-danger" style="font-size:3rem;"></i>
                    <p class="small mt-2 text-truncate">${file.name}</p>
                </div>
            `;
        }
        // Video
        else if (file.type.startsWith('video/')) {
            const videoURL = URL.createObjectURL(file);
            previewContent = `
                <video controls style="width:100%; height:150px; object-fit:cover;">
                    <source src="${videoURL}">
                </video>
            `;
        }

        item.innerHTML = `
            ${previewContent}
            <small class="d-block text-truncate mt-1" title="${file.name}">
                ${file.name}
            </small>
            <small class="text-muted">${(file.size / 1024).toFixed(1)} KB</small>
            <button type="button"
                    class="btn btn-sm btn-danger position-absolute top-0 end-0 m-1">
                🗑
            </button>
        `;

        item.querySelector('button').addEventListener('click', () => {
            removeFile(file, item);
        });

        previewContainer.appendChild(item);
    }

    function removeFile(file, element) {
        const files = [...dataTransfer.files].filter(f => f !== file);
        dataTransfer = new DataTransfer();
        files.forEach(f => dataTransfer.items.add(f));
        fileInput.files = dataTransfer.files;
        element.remove();
    }

});
