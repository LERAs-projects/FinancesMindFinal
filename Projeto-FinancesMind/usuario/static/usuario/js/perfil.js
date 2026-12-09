document.addEventListener("DOMContentLoaded", () => {
    // painel de edição do perfil
    const btnEditarPerfil = document.getElementById("btn-edit-perfil");
    const editPerfil = document.getElementById("edit-perfil");
    const closeEdit = editPerfil.querySelector(".close");
    const btnVoltar = document.getElementById("btn-voltar");

    const abrir = () => {
        editPerfil.classList.add("show-edit");
        editPerfil.classList.remove("hidden-edit");
    };
    const fechar = () => {
        editPerfil.classList.remove("show-edit");
        editPerfil.classList.add("hidden-edit");
    };

    btnEditarPerfil.addEventListener("click", (e) => {
        e.stopPropagation();           // evita que este mesmo clique feche o painel logo em seguida
        abrir();
    });
    closeEdit.addEventListener("click", fechar);
    btnVoltar.addEventListener("click", fechar);
    document.addEventListener("click", (e) => {      // clique fora do painel fecha
        if (editPerfil.classList.contains("show-edit") && !editPerfil.contains(e.target)) {
            fechar();
        }
    });

    // foto de perfil
    const inputFoto = document.getElementById("input-foto");
    const btnFoto = document.getElementById("btn-edit-foto");
    const fotos = document.querySelectorAll(".foto-usuario");

    if (inputFoto && btnFoto) {
        btnFoto.addEventListener("click", () => inputFoto.click());   // abre o seletor
        inputFoto.addEventListener("change", () => {
            const arquivo = inputFoto.files[0];
            if (!arquivo) return;                                      // aqui o return está dentro de função
            fotos.forEach((img) => { img.src = URL.createObjectURL(arquivo); });
            inputFoto.form.submit();
        });
    }
});