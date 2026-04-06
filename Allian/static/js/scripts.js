$(document).ready(function() {
    // Variáveis
    var MembroUrl = 'https://allian.pythonanywhere.com/membros/lista/';
    var OSUrl = 'https://allian.pythonanywhere.com/os/lista/';
    var searchBtn = $('#search-btn');
    var searchForm = $('#search-form');
    var dataBtn     = $('#data-btn');
    var dataBtnMembro     = $('#data-btn-membro');
    var dataBtnOS     = $('#data-btn-os');
    var dataForm    = $('#data-form');
    var filterOS      = $('#filterOS');
    var filtroAniversario = $('#filtro_aniversario');
    var form = $('#createForm');
    var openModalBtn = $('#openModalBtn');
    var voltarBtn = $('#voltarBtn');
    var idNome = $('#id_nome');
    var idSistema = $('#id_id_sistema');
    var campoAtividade = $('#id_atividade');
    var idNomeComputador = $('#id_nome_computador');
    //Função do Toastify
    let cor_verde = "linear-gradient(to right, #00b09b, #96c93d)";
    let cor_vermelho = "linear-gradient(to right, #ff416c, #ff4b2b)";
    let cor_amarelo = "linear-gradient(to right, #ff9f00, #ff6f00)";
    let cor_info = "linear-gradient(to right, #02202B, #017AB1)";
    let cor_padrao = "linear-gradient(to right, #333, #555)";
    // Ícones do Toast
    let ic_verde = "<i class='fa-solid fa-circle-check'></i>";
    let ic_vermelho = "<i class='fa-solid fa-circle-xmark' style='float: none; color: white; margin: 0;'></i>";
    let ic_amarelo = "<i class='fa-solid fa-triangle-exclamation'></i>";
    let ic_info = "<i class='fa-solid fa-circle-exclamation'></i>";
    let ic_padrao = "<i class='fa-solid fa-hourglass-end'></i>";
    function toast(msg, cor="#333") {
        Toastify({text: msg, duration: 5000, gravity: "top", position: "center", style:{background: cor}, stopOnFocus: true, escapeMarkup: false,
            onClick: function () {
                let toastElements = document.querySelectorAll(".toastify");
                toastElements.forEach(el => {
                    el.style.transition = "opacity 0.5s ease-out";
                    el.style.opacity = "0";
                    setTimeout(() => el.remove(), 500);
                });
            },
        }).showToast();
    }
    // Mudança de PF e PJ
    function atualizarCampo() {
        let tipoPessoa = $("#id_pessoa").val();
        let labelCpfCnpj = $("label[for='id_cnpj']");
        let labelnome = $("label[for='id_razao_social']");
        let labelapelido = $("label[for='id_nome']");
        let labelIE = $("label[for='id_inscricao_estadual']");
        let inputCpfCnpj = $("#id_cnpj");
        if (tipoPessoa === "Física") {
            labelCpfCnpj.text("CPF*");
            labelnome.text("Nome Completo*");
            labelapelido.text("Apelido*");
            labelIE.text("RG");
            inputCpfCnpj.unmask().mask("000.000.000-00"); // Máscara para CPF
            $('#loadingModal').modal('hide');
        } else {
            labelCpfCnpj.text("CNPJ*");
            labelnome.text("Razão Social*");
            labelapelido.text("Fantasia*");
            labelIE.text("Inscrição Estadual");
            inputCpfCnpj.unmask().mask("00.000.000/0000-00"); // Máscara para CNPJ
        }
    }
    $("#id_cnpj").mask("00.000.000/0000-00");
    atualizarCampo(); // Executa ao carregar a página com valor existente
    $("#id_pessoa").change(atualizarCampo); // Executa ao mudar o valor
    //
    $('.form-control').addClass('form-control-sm');
    $('.form-select').addClass('form-select-sm');
    $('.btn').addClass('btn-sm');
    // Teste de envio de mensagens
    $('.btn-enviar').on('click', function () {
        const id = $(this).data('id');
        $.ajax({
            url: `/empresas/env.msg/${id}/`,
            method: 'POST',
            headers: {'X-CSRFToken': getCookie('csrftoken')},
            success: function (response) {
                toast(`${ic_verde} ${response.message}!`, cor_verde);
                $("#modalEnvMens").modal("hide");
                $("#modalConfirmarEnvMens").modal("hide");
            },
            error: function (xhr) {
                const msg = xhr.responseJSON?.message || "Erro ao enviar mensagem.";
                toast(`${ic_vermelho} ${msg}!`, cor_vermelho);
            }
        });
    });
    function getCookie(name) {
        let cookieValue = null;
        if (document.cookie && document.cookie !== "") {
            const cookies = document.cookie.split(";");
            for (let i = 0; i < cookies.length; i++) {
                const cookie = cookies[i].trim();
                if (cookie.startsWith(name + "=")) {
                    cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
                    break;
                }
            }
        }
        return cookieValue;
    }
    // Mascara de telefone
    function maskInput1(input) {
        setTimeout(function () {
            var v = phoneMask(input.val());
            if (v !== input.val()) {
                input.val(v);
            }
        }, 1);
    }
    $("#id_tel_mens").on("input", function () {
        maskInput1($(this));
    });
    // Teste de Mensagem após CRUD
    let messageContainer1 = $("#toast-messages");
    if (messageContainer1.length) {
        let messages;
        try {
            messages = JSON.parse(messageContainer1.attr("data-messages"));
        } catch (e) {
            console.error("Erro ao analisar JSON:", e);
            return;
        }
        if (messages && messages.length > 0) {
            messages.forEach(msg => {
                if (msg && msg.text) {
                    toast(`${ic_vermelho} ${msg.text}!`, cor_vermelho);
                }
            });
        }
    }
    let messageContainer = $("#django-messages");
    if (messageContainer.length) {
        let messages = JSON.parse(messageContainer.attr("data-messages"));
        messages.forEach(msg => {
            let bgColor, icon;

            switch (msg.tag) {
                case "success":
                    toast(`${ic_verde} ${msg.text}!`, cor_verde);
                    break;
                case "error":
                    toast(`${ic_vermelho} ${msg.text}!`, cor_vermelho);
                    break;
                case "warning":
                    toast(`${ic_amarelo} ${msg.text}!`, cor_amarelo);
                    break;
                case "info":
                    toast(`${ic_info} ${msg.text}!`, cor_info);
                    break;
                default:
                    toast(`${ic_padrao} ${msg.text}!`, cor_padrao);
            }
        });
    }
    // Botão de copiar
    $(".copiar").on("click", function () {
        let link = $(this).closest(".btn-group").find(".link-rillpay").attr("href");
        if (!link) {
            console.error("Link não encontrado!");
            return; // Se o link não for encontrado, sair da função
        }
        if (navigator.clipboard) {
            navigator.clipboard.writeText(link).then(() => {
                toast(`${ic_verde} Link Rillpay copiado!`, cor_verde);
            }).catch(err => console.error("Erro ao copiar: ", err));
        } else {
            // Fallback para navegadores antigos
            let tempInput = $("<input>");
            $("body").append(tempInput);
            tempInput.val(link).select();
            document.execCommand("copy");
            tempInput.remove();
            toast(`${ic_verde} Link Rillpay copiado!`, cor_verde);
        }
    });
    // Teste
    document.addEventListener("DOMContentLoaded", function() {
        var link = document.createElement("link");
        link.rel = "shortcut icon";
        link.href = "https://allian.pythonanywhere.com/static/img/favicon.ico";
        link.type = "image/x-icon";
        document.head.appendChild(link);
    });
    $('#doc-botao').on('mouseenter', function () {
        $('#icone-botao').css('color', 'white'); // Altere para a cor desejada
    });
    $('#doc-botao').on('mouseleave', function () {
        $('#icone-botao').css('color', 'black'); // Retorne à cor original
    });
    // Função de Mudanças em Massa
    const $checkbox = $("#toggle-data-agendamento");
    const $dataAgendamento = $("#id_data_agendamento");
    // Quando o checkbox muda
    $checkbox.change(function () {
        if ($(this).is(":checked")) {
            $dataAgendamento.prop("disabled", false);
        } else {
            $dataAgendamento.prop("disabled", true).val("");
        }
    });
    $('#id_tipo_mensalidade').on('change', function () {
        const tp_mens = $(this).val();
        if (tp_mens === 'Boleto') {
            $("#id_num_contrato").prop("disabled", false);
        } else if (tp_mens === "Pix") {
            $("#id_num_contrato").prop("disabled", true).val("");
        }
    });
    // Coluna de Marcar células na Tabela
    function updateMassChangesButton() {
        const taskCheckboxes = $(".task-checkbox");
        const massChangesButton = $("#update-selected");
        if (!massChangesButton.length) {
            console.warn("O botão 'update-selected' não foi encontrado.");
            return;
        }
        const anyChecked = taskCheckboxes.is(":checked");
        massChangesButton.prop("disabled", !anyChecked);
    }
    function toggleSelectAll() {
        const selectAllCheckbox = $("#select-all");
        const taskCheckboxes = $(".task-checkbox");
        const isChecked = selectAllCheckbox.is(":checked");
        taskCheckboxes.prop("checked", isChecked);
        updateMassChangesButton();
    }
    function toggleTaskCheckbox(cell) {
        const checkbox = $(cell).find("input[type='checkbox']");
        if (checkbox.length) {
            checkbox.prop("checked", !checkbox.is(":checked"));
            checkIfAllSelected();
            updateMassChangesButton();
        }
    }
    function checkIfAllSelected() {
        const selectAllCheckbox = $("#select-all");
        const taskCheckboxes = $(".task-checkbox");
        const allChecked = taskCheckboxes.length && taskCheckboxes.length === taskCheckboxes.filter(":checked").length;
        const someChecked = taskCheckboxes.filter(":checked").length > 0;
        selectAllCheckbox.prop("checked", allChecked);
        selectAllCheckbox.prop("indeterminate", !allChecked && someChecked);
    }
    $(".form-check-label").click(function (e) {
        e.preventDefault();
        const switchInput = $("#" + $(this).attr("for"));
        switchInput.prop("checked", !switchInput.is(":checked"));
    });
    window.toggleSelectAll = toggleSelectAll;
    window.toggleTaskCheckbox = toggleTaskCheckbox;
    window.checkIfAllSelected = checkIfAllSelected;
    window.updateMassChangesButton = updateMassChangesButton;
    // Função para fechar completamente o modal 'gerarVisitasModal'
    function closeGerarVisitasModal() {
        var modalInstance = bootstrap.Modal.getInstance($("#gerarVisitasModal")[0]);
        if (modalInstance) modalInstance.hide();
        $("body").removeClass("modal-open");
        $(".modal-backdrop").remove();
        $("body").css({
            overflow: "",
            paddingRight: "",
        });
    }
    // Função para fechar completamente o modal 'staticBackdrop'
    function closeStaticBackdrop() {
        var modalInstance = bootstrap.Modal.getInstance($("#staticBackdrop")[0]);
        if (modalInstance) modalInstance.hide();
        $("body").removeClass("modal-open");
        $(".modal-backdrop").remove();
        $("body").css({
            overflow: "",
            paddingRight: "",
        });
    }
    // Botão "Não" no modal 'staticBackdrop'
    $("#btnRecusa").on("click", function () {
        closeStaticBackdrop();
    });
    // Modal de Confirmação para envio de mensalidade
    $(".btn-env-mens").on("click", function() {
        let empresaId = $(this).attr("data-env-mens-id");
        let modalEnvMens = new bootstrap.Modal($("#modalEnvMens")[0]);
        // Exibe o modal de confirmação sem fechar o de opções
        modalEnvMens.show();
    });
    $(".env-mens").on("click", function () {
        let vencimento = $("#vencimento").val();
        // Abre modal de confirmação antes do envio
        let modalConfirmar = new bootstrap.Modal($("#modalConfirmarEnvMens")[0]);
        modalConfirmar.show();
        $(".confirm-env-mens").off("click").on("click", function () {
            $("#loadingModal").modal("show");
            // Envia via AJAX após confirmação
            $.ajax({
                url: "/empresas/enviar-mensagem-todos/",  // Substitua pela URL correta
                method: "POST",
                data: {
                    vencimento: vencimento,
                    csrfmiddlewaretoken: $("[name=csrfmiddlewaretoken]").val()
                },
                success: function (response) {
                    toast(`${ic_verde} ${response.message}!`, cor_verde);
                    $("#modalEnvMens").modal("hide");
                    $("#modalConfirmarEnvMens").modal("hide");
                    $("#loadingModal").modal("hide");
                },
                error: function (xhr) {
                    const msg = xhr.responseJSON?.message || "Erro ao enviar mensagem.";
                    toast(`${ic_vermelho} ${msg}!`, cor_vermelho);
                    $("#loadingModal").modal("hide");
                }
            });
            // Fechar os modais
            let modalMenu = $("#modalEnvMens");
            let modalConfirmarEnvMens = $("#modalConfirmarEnvMens");
            let modalMenuInstance = bootstrap.Modal.getInstance(modalMenu[0]);
            let modalConfirmarEnvMensInstance = bootstrap.Modal.getInstance(modalConfirmarEnvMens[0]);
            if (modalMenuInstance) modalMenuInstance.hide();
            if (modalConfirmarEnvMensInstance) modalConfirmarEnvMensInstance.hide();
        });
    });
    $(".confirm-env-mens").on("click", function() {
        let modalMenu = $("#modalEnvMens");
        let modalConfirmarEnvMens = $("#modalConfirmarEnvMens");
        // Fecha ambos os modais após a exclusão
        let modalMenuInstance = bootstrap.Modal.getInstance(modalMenu);
        let modalConfirmarEnvMensInstance = bootstrap.Modal.getInstance(modalConfirmarEnvMens);
        if (modalMenuInstance) modalMenuInstance.hide();
        if (modalConfirmarEnvMensInstance) modalConfirmarEnvMensInstance.hide();
    });
    $(".btn-cancelar").on("click", function() {
        let modalDelete = bootstrap.Modal.getInstance($(this).closest(".modal"));
        if (modalDelete) modalDelete.hide();
    });
    // Captura os atalhos de teclado
    $(document).on("keydown", function(event) {
        let modalConfirm = $(".modal.show[id^='modalConfirmarEnvMens']");
        if (!modalConfirm.length) return;
        if (event.key.toLowerCase() === "s") {
            modalConfirm.find(".confirm-env-mens").trigger("click");
        } else if (event.key.toLowerCase() === "n") {
            modalConfirm.find(".btn-cancelar").trigger("click");
        }
    });
    // Modal de empresa
    $(".btn-delete").on("click", function() {
        let empresaId = $(this).attr("data-empresa-id");
        let modalDelete = new bootstrap.Modal($("#confirmDeleteModal" + empresaId)[0]);
        // Exibe o modal de confirmação sem fechar o de opções
        modalDelete.show();
    });
    $(".confirm-delete").on("click", function() {
        let empresaId = $(this).attr("data-empresa-id");
        let modalMenu = $("#menuModal" + empresaId)[0];
        let modalDelete = $("#confirmDeleteModal" + empresaId)[0];
        // Fecha ambos os modais após a exclusão
        let modalMenuInstance = bootstrap.Modal.getInstance(modalMenu);
        let modalDeleteInstance = bootstrap.Modal.getInstance(modalDelete);
        if (modalMenuInstance) modalMenuInstance.hide();
        if (modalDeleteInstance) modalDeleteInstance.hide();
    });
    $(".btn-cancel").on("click", function() {
        let modalDelete = bootstrap.Modal.getInstance($(this).closest(".modal")[0]);
        if (modalDelete) modalDelete.hide();
    });
    // Captura os atalhos de teclado
    $(document).on("keydown", function(event) {
        let modalConfirm = $(".modal.show[id^='confirmDeleteModal']");
        if (!modalConfirm.length) return;
        if (event.key.toLowerCase() === "s") {
            modalConfirm.find(".confirm-delete").trigger("click");
        } else if (event.key.toLowerCase() === "n") {
            modalConfirm.find(".btn-cancel").trigger("click");
        }
    });
    $(document).on("click", "#botoes-modal", function () {
        var actionType = $(this).data("id"); // Identifica a ação associada ao botão
        var menuModal = bootstrap.Modal.getInstance($("#menuModal" + actionType)[0]);
        var docModal = bootstrap.Modal.getInstance($("#documentModal" + actionType)[0]);// Obtem o modal atualmente aberto
        var loadingModal = new bootstrap.Modal($("#loadingModal")[0]);
        // Fecha o modal de menu antes de exibir o spinner
        if (menuModal) {
            menuModal.hide();
        }
        if (docModal) {
            docModal.hide();
        }
        setTimeout(function () {
            loadingModal.show(); // Exibe o spinner após o modal de menu ser fechado
        }, 300);
    });
    $("#confirmBtn").on("click", function () {
        setTimeout(function () {
            var loadingModal = new bootstrap.Modal($("#loadingModal")[0]);
            loadingModal.show();
        }, 300);
        form.submit();
    });
    // Atalhos de teclado para o modal 'staticBackdrop'
    $("#staticBackdrop").on("keydown", function (e) {
        var keyCode = e.which || e.keyCode;
        if (keyCode === 83) { // 'S'
            $("#confirmBtn").click();
        } else if (keyCode === 78 || keyCode === 27) { // 'N' ou 'ESC'
            closeStaticBackdrop();
        }
    });
    // Botão "Não" no modal 'gerarVisitasModal'
    $("#btnCloseGerarVisitas").on("click", function () {
        closeGerarVisitasModal();
    });
    $("#gerarVisitasModal").on("keydown", function (e) {
        var keyCode = e.which || e.keyCode;

        if (keyCode === 27) { // 'ESC'
            closeGerarVisitasModal();
        }
    });
    $('#gerarVisitasModal').on('shown.bs.modal', function () {
        $('#cidade_origem').focus();
    });
    $('#exampleModal').on('shown.bs.modal', function () {
       $('#cid_emp').focus();
    });
    // Abrir o segundo modal e focar nele
    $('#openModalBtn1').click(function () {
        $('#staticBackdrop2').modal('show');
        $('#staticBackdrop2').on('shown.bs.modal', function () {
            $(this).focus();
        });
    });
    // Fechar os dois modais ao clicar em "Sim"
    $('#confirmBtn, #confirmBtn1').click(function () {
        $('#staticBackdrop2').modal('hide');
        $('#gerarVisitasModal').modal('hide');
    });
    // Fechar apenas o segundo modal ao clicar em "Não"
    $('#btnRecusa1').click(function () {
        $('#staticBackdrop2').modal('hide');
        $('#gerarVisitasModal').modal('show');
    });
    // Adicionar evento de tecla ao modal de confirmação
    $('#staticBackdrop2').on("keydown", function (e) {
        var keyCode = e.which || e.keyCode;
        if (keyCode === 83) { // 'S' - Confirmar
            $("#confirmBtn1").click();
        } else if (keyCode === 78 || keyCode === 27) { // 'N' ou 'ESC' - Fechar apenas o modal de confirmação
            $("#btnRecusa1").click();
        }
    });
    // Localizador de Coordenadas de Cidade
    function buscarCoordenadas(cidade) {
        $.get("/geocoding/", { cidade: cidade }).done(function(resp) {
                $('#id_latitude').val(resp.lat);
                $('#id_longitude').val(resp.lon);
                console.log(resp);
            })
            .fail(function(xhr) {
                console.error("Erro:", xhr.responseJSON?.error || "Erro desconhecido");
            });
    }
    // Verificar se o campo cidade já está preenchido e buscar coordenadas ao carregar a página
    const cidade = $('#id_cidade, #cidade_origem').val();
    if (cidade) {
        buscarCoordenadas(cidade);
    }
    // Adicionar um evento para buscar as coordenadas quando o campo cidade mudar
    $('#id_cidade, #cidade_origem').on('change', function() {
        const cidade = $(this).val();
        if (cidade) {
            buscarCoordenadas(cidade);
        } else {
            // Limpar os campos de latitude e longitude se a cidade for apagada
            $('#id_latitude').val('');
            $('#id_longitude').val('');
        }
    });
    //Campo de Foto
    $('#logo-preview').on('click', function() {
        $('#id_logo').click();// Simula o clique no input de arquivo
    });
    $('#id_logo').on('change', function(event) {
        var reader = new FileReader();
        reader.onload = function(e) {
            $('#logo-preview').attr('src', e.target.result);  // Troca a imagem
        };
        reader.readAsDataURL(event.target.files[0]);  // Lê o arquivo selecionado
    });
    function previewImage(event) {
        var reader = new FileReader();
        reader.onload = function() {
            var output = $('#logo-preview');
            output.src = reader.result; // Atualiza a imagem de visualização
        };
        reader.readAsDataURL(event.target.files[0]);
    }
    //Habilitar/Desabilitar Período de Datas
    $('#tabelas-lista').addClass('table-hover');
    //Campo Data
    function verificarEstadoSwitch(selector, target) {
        $(target).prop('disabled', !$(selector).prop('checked'));
    }
    function verificarEstadoUsarData() {
        const usarDataAtivo = $('#usar-data').val() === 'Sim';
        $('#data, #data_inicio, #data_fim, #data_inicio1, #data_fim1').prop('disabled', !usarDataAtivo);
    }
    // Verifica os estados iniciais ao carregar a página
    verificarEstadoUsarData();
    verificarEstadoSwitch('#switchData', '#dtVisita, #pxVisita');
    verificarEstadoSwitch('#switchEmp', '#id_envio_xml1');
    verificarEstadoSwitch('#switchIdSis', '#prin');
    verificarEstadoSwitch('#switchTp', '#tp-mens');
    verificarEstadoSwitch('#switchEnviar', '#envio_mensalidade');
    verificarEstadoSwitch('#switchIdSis1', '#prin1');
    verificarEstadoSwitch('#switchSit', '#id_btn_sit');
    verificarEstadoSwitch('#switchSeg', '#seg-emp');
    // Eventos de mudança
    $('#usar-data').change(verificarEstadoUsarData);
    $('#switchData').change(function () {
        verificarEstadoSwitch('#switchData', '#dtVisita, #pxVisita');
    });
    $('#switchEmp').change(function () {
        verificarEstadoSwitch('#switchEmp', '#id_envio_xml1');
    });
    $('#switchTp').change(function () {
        verificarEstadoSwitch('#switchTp', '#tp-mens');
    });
    $('#switchEnviar').change(function () {
        verificarEstadoSwitch('#switchEnviar', '#envio_mensalidade');
    });
    $('#switchIdSis').change(function () {
        verificarEstadoSwitch('#switchIdSis', '#prin');
    });
    $('#switchIdSis1').change(function () {
        verificarEstadoSwitch('#switchIdSis1', '#prin1');
    });
    $('#switchSit').change(function () {
        verificarEstadoSwitch('#switchSit', '#id_btn_sit');
    });
    $('#switchSeg').change(function () {
        verificarEstadoSwitch('#switchSeg', '#seg-emp');
    });
    // Garante o funcionamento ao clicar no label dos switches
    $('label[for="switchEmp"], label[for="switchTp"], label[for="switchEnviar"], label[for="switchIdSis"], label[for="switchIdSis1"], label[for="switchSit"], label[for="switchSeg"]').on('click', function (e) {
        e.preventDefault();
        const switchIdSis = $(this).attr('for');
        const switchElement = $(`#${switchIdSis}`);
        switchElement.prop('checked', !switchElement.prop('checked')).trigger('change');
    });
    $('#voltarBtn').click(function(e) {
        e.preventDefault();
        $('#loadingModal').modal('hide'); // Esconde o modal
        $(this).prop('disabled', true);
        var previousPage = document.referrer;
        if (previousPage) {
            setTimeout(function() {
                window.location.href = previousPage;
            }, 300);
        } else {
            setTimeout(function() {
                window.location.href = '/lista/';
            }, 300);
        }
    });
    $(window).on('beforeunload', function() {
        $('#loadingModal').modal('show');
    });
    $(window).on('load', function() {
        $('#loadingModal').modal('hide');
    });
    //Função de Incluir Itens no Chamado
    let editingItem = null; // Variável para armazenar o item que está sendo editado
    let originalItemValue = ''; // Variável para armazenar o valor original do item antes da edição
    $('#addItemBtn').click(function() {
        const itemValue = $('#id_itens').val().trim();
        if (itemValue && !editingItem) { // Verifica se não estamos editando
            const newRow = `
                <tr>
                    <td style="text-align: justify;">${itemValue}</td>
                    <td style="text-align: justify;">
                        <button type="button" class="btn btn-success btn-sm editItemBtn">Editar</button>
                        <button type="button" class="btn btn-danger btn-sm deleteItemBtn">Excluir</button>
                    </td>
                </tr>
            `;
            $('#itensTable tbody').append(newRow);
            atualizarCampoOculto();
            $('#id_itens').val('').focus();
        } else if (editingItem) {
            editingItem.find('td').first().text(itemValue);
            atualizarCampoOculto();
            fecharModal();
        }
    });
    $(document).on('click', '.editItemBtn', function() {
        const itemId = $(this).data('id');
        $('.modal-title').html('<i class="fa-solid fa-pen-to-square"></i> Editar Item: ' + itemId);
        currentEditingItem = $(this).closest('tr');
        const itemValue = currentEditingItem.find('td').eq(0).text().trim();
        const itemPrice = currentEditingItem.find('td').eq(1).text().trim();
        $('#editItemInput').val(itemValue);
        $('#editValorItemInput').val(itemPrice);
        $('#editItemModal').modal('show');
    });
    $('#saveEditBtn').click(function() {
        const updatedValue = $('#editItemInput').val().trim();
        if (updatedValue && editingItem) {
            editingItem.find('td').first().text(updatedValue);
            atualizarCampoOculto();
            fecharModal(); // Fecha o modal aqui
        }
    });
    // Lógica para excluir um item
    $('#itensTable').on('click', '.deleteItemBtn', function() {
        $(this).closest('tr').remove();
        atualizarCampoOculto();
    });
    function fecharModal() {
        $('#editItemModal').modal('hide').on('hidden.bs.modal', function () {
            $('body').removeClass('modal-open'); // Remove a classe modal-open do corpo
            $('.modal-backdrop').remove(); // Remove o backdrop do modal
        });
        editingItem = null;
        originalItemValue = '';
    }
    function atualizarCampoOculto() {
        const items = $('#itensTable tbody tr').map(function() {
            return $(this).find('td').first().text().trim();
        }).get().join(',');
        $('#id_itens_chamado').val(items);
    }
    //
    // O.S
    //
    class ItemManager {
        constructor(tableSelector, hiddenInputSelector) {
            this.table = $(tableSelector);
            this.hiddenInput = $(hiddenInputSelector);
            this.currentEditingItem = null; // Armazena o item que está sendo editado
            this.itemCount = this.table.find('tbody tr').length + 1; // Inicializa com o número de itens existentes
        }
        addItem(itemValue, itemPrice) {
            if (!this.currentEditingItem) {
                const formattedCount = String(this.itemCount).padStart(3, '0'); // Formata o número com três dígitos
                const newRow = `
                    <tr>
                        <td>${formattedCount}</td> <!-- Coluna de contagem formatada -->
                        <td>${itemValue}</td>
                        <td>${itemPrice}</td>
                        <td>
                            <button type="button" class="btn btn-success btn-sm editItemBtn"><i class="fas fa-edit" title="Editar" style="color: white;"></i></button>
                            <button type="button" class="btn btn-danger btn-sm deleteItemBtn"><i class="fas fa-trash" title="Deletar" style="color: white;"></i></button>
                        </td>
                    </tr>
                `;
                this.table.find('tbody').append(newRow); // Adiciona nova linha ao final
                this.itemCount++; // Incrementa a contagem para o próximo item
            } else {
                this.updateItem(itemValue, itemPrice);
            }
            this.updateHiddenInput(); // Atualiza o campo oculto
        }
        updateItem(itemValue, itemPrice) {
            this.currentEditingItem.find('td').eq(1).text(itemValue); // Atualiza o valor do produto
            this.currentEditingItem.find('td').eq(2).text(itemPrice); // Atualiza o valor do preço
            this.currentEditingItem = null; // Limpa a edição após salvar
        }
        setEditingItem(row) {
            this.currentEditingItem = row; // Armazena a linha do item que está sendo editado
            const itemNumber = row.find('td').eq(0).text().trim(); // Obtém o número do item na primeira coluna
            const itemValue = row.find('td').eq(1).text().trim(); // Obtém o valor do produto
            const itemPrice = row.find('td').eq(2).text().trim(); // Obtém o valor do preço
            // Atualiza o título do modal com o número do item
            $('#editItemModal .modal-title').html('<i class="fa-solid fa-pen-to-square"></i> Editar Item: ' + itemNumber);
            // Preenche os campos do modal com os valores do item
            $('#editItemInput').val(itemValue);
            $('#editValorItemInput').val(itemPrice);
            $('#editItemModal').modal('show'); // Mostra o modal de edição
        }
        deleteItem(button) {
            $(button).closest('tr').remove(); // Remove a linha da tabela
            this.updateHiddenInput(); // Atualiza o campo oculto
        }
        updateHiddenInput() {
            const items = this.table.find('tbody tr').map(function() {
                const item = $(this).find('td').eq(1).text().trim(); // Produto agora na segunda coluna
                const price = $(this).find('td').eq(2).text().trim(); // Preço agora na terceira coluna
                return item && price ? { produto: item, valor: price } : null;
            }).get().filter(Boolean);
            this.hiddenInput.val(JSON.stringify(items));
        }
        clearEditing() {
            this.currentEditingItem = null; // Limpa a referência ao item editado
        }
    }
    const itemManager = new ItemManager('#itensTableProduto', '#id_itens_os');
    // Adicionar item ao clicar no botão
    $('#addItemValorBtn').click(function() {
        const itemValue = $('#id_produtos').val().trim();
        const itemPrice = $('#id_valor').val().trim();
        if (itemValue && itemPrice) {
            itemManager.addItem(itemValue, itemPrice);
            $('#id_produtos').val('').focus(); // Limpa o campo de produtos
            $('#id_valor').val('0,00'); // Limpa o campo de valor
        }
    });
    // Abrir modal para edição do item
    $(document).on('click', '.editItemBtn', function() {
        itemManager.setEditingItem($(this).closest('tr')); // Chama o método para configurar o item para edição
    });
    // Salvar edição do item
    $('#saveEditBtn').click(function() {
        const updatedValue = $('#editItemInput').val().trim();
        const updatedPrice = $('#editValorItemInput').val().trim();
        if (updatedValue && updatedPrice) {
            itemManager.updateItem(updatedValue, updatedPrice); // Atualiza o item
            $('#editItemModal').modal('hide'); // Fecha o modal após salvar
            $('form').submit(function() {
                itemManager.updateHiddenInput();
            }); // Atualiza o campo oculto
            $('#id_produtos').val('').focus(); // Limpa o campo de produtos
            $('#id_valor').val(''); // Limpa o campo de valor
        }
    });
    // Excluir item
    $('#itensTableProduto').on('click', '.deleteItemBtn', function() {
        itemManager.deleteItem(this); // Chama o método para excluir o item
    });
    // Ao fechar o modal de edição, limpar a referência
    $('#editItemModal').on('hidden.bs.modal', function () {
        itemManager.clearEditing(); // Limpa a referência ao item editado
    });
    //Modal presente em Lista - Tarefas
    $('#colaborador_select, #colaboradores').select2({
        placeholder: 'Selecione um ou mais colaboradores',
        allowClear: true
    });
    $('#col').select2({
        placeholder: 'Escolha uma opção',
        allowClear: true
    });
    $('#seg-emp').select2({
        placeholder: 'Selecione',
        allowClear: true
    });
    $('#segmento').select2({
        placeholder: 'Selecione uma opção',
        allowClear: true
    });
    $('#id_ramo').select2({
        placeholder: 'Escolha uma opção',
        allowClear: true
    });
    $('#id_categorias, #id_acao').select2({
        placeholder: 'Escolha uma opção',
        allowClear: true
    });
    $('#select-all').on('click', function() {
        var checkboxes = $('input[name="multi"]');
        checkboxes.prop('checked', this.checked);
        toggleUpdateButton();
    });
    $('.task-checkbox').on('change', toggleUpdateButton);
    function toggleUpdateButton() {
        var selectedCheckboxes = $('.task-checkbox:checked');
        $('#update-selected').prop('disabled', selectedCheckboxes.length === 0);
    }
    $('#update-selected').on('click', function() {
        var selectedCheckboxes = $('.task-checkbox:checked');
        var multiIds = selectedCheckboxes.map(function() {
            return this.value;
        }).get();
        var container = $('#multi-hidden-container');
        container.empty();
        $.each(multiIds, function(index, id) {
            var input = $('<input>').attr({
                type: 'hidden',
                name: 'multi',  // Certifique-se de que o nome está correto e igual ao que é esperado na view
                value: id
            });
            container.append(input);
        });
        $('#selected-count').text(multiIds.length);
    });
    //Consulta de CNPJ e CEP
    function mascaraFone(phone) {
        let cleanedPhone = phone.replace(/\D/g, '');
        if (cleanedPhone.length > 2) {
            // Condição para números com o terceiro dígito sendo 8 ou 9
            if (cleanedPhone[2] === '8' || cleanedPhone[2] === '9') {
                cleanedPhone = cleanedPhone.slice(0, 2) + '9' + cleanedPhone.slice(2);
                return cleanedPhone.replace(/^(\d{2})(\d{5})(\d{4})$/, '($1) $2-$3');
            }
            // Nova condição para números com o terceiro dígito sendo 4, 5 ou 6
            else if (cleanedPhone[2] === '4' || cleanedPhone[2] === '5' || cleanedPhone[2] === '6') {
                return cleanedPhone.replace(/^(\d{2})(\d{4})(\d{4})$/, '($1) $2-$3');
            }
        }
        return cleanedPhone.replace(/^(\d{2})(\d{4,5})(\d{4})$/, '($1) $2-$3');
    }
    function removeAccents(str) {
        const accents = [
            {base: 'a', letters: /[áàãâä]/g},
            {base: 'e', letters: /[éèêë]/g},
            {base: 'i', letters: /[íìîï]/g},
            {base: 'o', letters: /[óòõôö]/g},
            {base: 'u', letters: /[úùûü]/g},
            {base: 'c', letters: /[ç]/g},
            {base: 'n', letters: /[ñ]/g},
        ];
        accents.forEach(function(accent) {
            str = str.replace(accent.letters, accent.base);
        });
        return str;
    }
    // API De Consulta CNPJ Com Inscrição Estadual
    $('#id_cnpj').on('blur', function(e) {
        let cnpj = $(this).val().replace(/\D/g, ''); // Remove todos os caracteres não numéricos
        $('#loadingModal').modal('show');
        fetch(`https://open.cnpja.com/office/${cnpj}`)
        .then(response => response.json())
        .then(data => {
            console.log(data);
            if (data.company) {
                $('#id_razao_social').val((data.company.name || "").toUpperCase()); // Razão social
                $('#id_nome').val((data.alias || "").toUpperCase()); // Nome fantasia
            }
            // Inscrição estadual, primeiro item da lista de registrations
            if (data.registrations && data.registrations.length > 0) {
                if (data.registrations[0].state === "PA") {
                    $('#id_inscricao_estadual').val((data.registrations[0].number || "").replace(/^(\d{2})(\d{3})(\d{3})(\d{1})$/, '$1.$2.$3-$4'));
                }
                else {
                    $('#id_inscricao_estadual').val((data.registrations[0].number || ""));
                }
            }
            $('#id_cep').val((data.address.zip || "").replace(/^(\d{5})(\d{3})$/, '$1-$2'));
            $('#id_endereco').val((data.address.street || "").toUpperCase());
            $('#id_numero').val(data.address.number || "");
            $('#id_bairro').val((data.address.district || "").toUpperCase());
            $('#id_cidade').val((data.address.city ? removeAccents(data.address.city) : "").toUpperCase());
            $('#id_estado').val((data.address.state || "").toUpperCase());
            // Telefone principal, se houver
            if (data.phones && data.phones.length > 0) {
                $('#id_fone, #id_contato_administrador').val(mascaraFone(data.phones[0].area + " " + data.phones[0].number || ""));
            }
            if (data.emails && data.emails.length > 0) {
                $('#id_email, #id_email_administrador').val(data.emails[0].address || "");
            }
            // CNAE principal
            $('#id_cnae_cod').val(data.mainActivity.id || "");
            $('#id_cnae_desc').val((data.mainActivity.text || "").toUpperCase());
            if (data.company.members?.length > 0) {
                $('#id_administrador').val((data.company.members[0].person.name || "").toUpperCase());
            }
        })
        .catch(error => console.error('Error fetching data:', error))
        .finally(() => {
            setTimeout(() => {
                $('#loadingModal').modal('hide');
            }, 3000);
        });
    });
    // API De Consulta de CEP
    function listen() {
        const options = {
            method: "GET",
            mode: "cors",
            caches: "default"
        };
        $('#id_cep_administrador').on('blur', function(e) {
            let cep = $(this).val();
            let search = cep.replace("-", "");
            $('#loadingModal').modal('show');
            fetch(`https://viacep.com.br/ws/${search}/json/`, options)
                .then((response) => response.json())
                .then(data => {
                    console.log(data);
                    $('#id_endereco_administrador').val((data.logradouro ? data.logradouro.toUpperCase() : ""));
                    $('#id_numero_administrador').val((data.numero ? data.numero.toUpperCase() : ""));
                    $('#id_bairro_administrador').val((data.bairro ? data.bairro.toUpperCase() : ""));
                    $('#id_cidade_administrador').val((data.localidade ? removeAccents(data.localidade) : "").toUpperCase());
                    $('#id_estado_administrador').val((data.uf ? data.uf.toUpperCase() : ""));
                })
                .catch(error => console.error('Error fetching data:', error));
            setTimeout(() => {
                $('#loadingModal').modal('hide');
            }, 3000);
        });
        let logradouro = $('#id_endereco_administrador').val();
        let numero = $('#id_numero_administrador').val();
        let bairro = $('#id_bairro_administrador').val();
        let localidade = $('#id_cidade_administrador').val();
        let uf = $('#id_estado_administrador').val();
        let json = {
            "logradouro": logradouro,
            "numero": numero,
            "bairro": bairro,
            "localidade": localidade,
            "uf": uf
        };
    }
    function init() {
        listen();
    }
    $(document).ready(function() {
        init();
    });
    // Seções dos Botões
    var empresaSecao = $('#empresa');
    var dados_sistemaSecao = $('#dados_sistema');
    var administradorSecao = $('#administrador');
    function hideAllSections() {
        $('.form-section').hide();
    }
    function updateButtonStyle(activeBtn, btn1, btn2) {
        activeBtn.addClass('btn-ativo').removeClass('btn-inativo');
        btn1.removeClass('btn-ativo btn-inativo');
        btn2.removeClass('btn-ativo btn-inativo');
    }
    function showSection(sectionId, activeBtn, btn1, btn2) {
        hideAllSections();
        $('#' + sectionId).show();
        updateButtonStyle(activeBtn, btn1, btn2);
    }
    hideAllSections();
    $(empresaSecao).show();
    const empresaBtn = $('#empresaBtn');
    const dados_sistemaBtn = $('#dados_sistemaBtn');
    const administradorBtn = $('#administradorBtn');
    $(empresaBtn).on('click', function() {
        showSection('empresa', empresaBtn, dados_sistemaBtn, administradorBtn);
    });
    $(dados_sistemaBtn).on('click', function() {
        showSection('dados_sistema', dados_sistemaBtn, empresaBtn, administradorBtn);
    });
    $(administradorBtn).on('click', function() {
        showSection('administrador', administradorBtn, empresaBtn, dados_sistemaBtn);
    });
    showSection('empresa', empresaBtn, dados_sistemaBtn, administradorBtn);
    //Modal de detalhes da O.S.
    $(document).on('click', '#info-icon', function() {
        var orderId = $(this).data('id');
        listarOrdensServico(orderId);
    });
    function listarOrdensServico(orderId) {
        $.ajax({
            url: '/os/detalhes_ajax/' + orderId + '/',
            type: 'GET',
            success: function(response) {
                $('.modal-header').css('background-color', '#191919');
                $('.modal-header').css('color', 'white');
                var valor_tot = '';
                if(response.vl_tot === null){
                    valor_tot = '0,00';
                } else {
                    valor_tot = response.vl_tot;
                }
                $('#detalhesModalLabel').html(
                    '<strong><i class="fa-solid fa-file-lines"></i> Detalhes da O.S. - Nº ' + response.id +'</strong>');
                var situacaoColor;
                var textColor = "white";
                if (response.situacao === "Aberta") {
                    situacaoColor = "#005eff";
                } else if (response.situacao === "Finalizada") {
                    situacaoColor = "#3CB371";
                } else {
                    situacaoColor = "#B22222";
                    textColor = "white";
                }
                var situacaoHTML = '<div class="col-md-2"><strong>Situação:</strong> ';
                situacaoHTML += '<input class="form-control" value="' + response.situacao + '" disabled="disabled"';
                if (situacaoColor !== "") {
                    situacaoHTML += ' style="background-color: ' + situacaoColor + '; color: ' + textColor + '; text-align: center;"';
                }
                situacaoHTML += '></div>';
                let itemCount = 1;
                $('#detalhesModalBody').html(
                    '<div class="row">' +
                       '<div class="col-md-3"><strong>Num. de Série:</strong> <input class="form-control" value="' + response.serial + '" disabled="disabled"></div>' +
                       '<div class="col-md-2"><strong>Dt. Emissão:</strong> <input class="form-control" value="' + response.data_emissao + '" disabled="disabled"></div>' +
                       '<div class="col-md-2"><strong>Dt. Entrega:</strong> <input class="form-control" value="' + response.data_entrega + '" disabled="disabled"></div>' +
                       '<div class="col-md-3"><strong>Protocolo:</strong> <input class="form-control" value="' + response.protocolo + '" disabled="disabled"></div>' +
                       situacaoHTML +
                    '</div><hr>' +
                    '<div class="row">' +
                       '<div class="col-md-9"><strong>Cliente - Empresa:</strong> <input class="form-control" value="' + response.cliente.nome + ' - ' + response.cliente.empresa.nome + '" disabled="disabled"></div>' +
                       '<div class="col-md-3"><strong>Telefone:</strong> <input class="form-control" value="' + response.cliente.tel + '" disabled="disabled"></div>' +
                    '</div><hr>' +
                    '<div class="row">' +
                       '<div class="col-md-3"><strong>Descrição:</strong> <input class="form-control" value="' + response.descricao + '" disabled="disabled"></div>' +
                       '<div class="col-md-9"><strong>Defeito:</strong> <input class="form-control" value="' + response.defeito + '" disabled="disabled"></div>' +
                    '</div><hr>' +
                    '<div class="row">' +
                       '<div class="col-md-3"><strong>Colaborador:</strong> <input class="form-control" value="' + response.colaborador + '" disabled="disabled"></div>' +
                       '<div class="col-md-9"><strong>Ação Realizada:</strong> <input class="form-control" value="' + response.solucao + '" disabled="disabled"></div>' +
                    '</div><hr>' +
                    '<div class="row">' +
                       '<div class="col-md-12"><strong>Itens Utilizados:</strong></div>' +
                    '</div><hr>' +
                    '<table class="table table-bordered table-striped" id="itensTableProduto" style="margin-left: 10px; width: 98.5%;">' +
                        '<thead class="table-dark"><tr><th>Itens</th><th>Descrição</th><th>Valor (R$)</th></tr></thead>' +
                        '<tbody>' +
                            // Aqui vamos adicionar os itens dinamicamente
                            response.itens.map(function(item) {
                                const formattedCount = String(itemCount).padStart(3, '0'); // Formata o contador com 3 dígitos
                                itemCount++; // Incrementa o contador
                                return `<tr>
                                            <td>${formattedCount}</td>
                                            <td>${item.produto}</td>
                                            <td>${item.valor}</td>
                                        </tr>`;
                            }).join('') +
                        '</tbody>' +
                    '</table>' +
                    '<div class="row">' +
                       '<div class="col-md-12"><strong>Valor Total: R$ ' + valor_tot + '</strong></div>' +
                    '</div><hr>' +
                    '<div class="row">' +
                       '<div class="col-md-12"><strong>Observações:</strong> <textarea class="form-control" disabled="disabled">' + response.obs + '</textarea></div>' +
                    '</div><hr>');
                    console.log(response.id);
                $('#detalhesModal').modal('show');
            },
            error: function(xhr, status, error) {
                console.error('Erro ao obter os detalhes da ordem de serviço:', error);
            }
        });
    }
    // notificações
    var notificationCount = 0;
    function formatarData(date, diaEMes = false) {
        var formattedDate = new Date(date);
        formattedDate.setMinutes(formattedDate.getMinutes() + formattedDate.getTimezoneOffset()); // Ajuste de fuso horário
        var dia = formattedDate.getDate();
        var mes = formattedDate.getMonth() + 1;
        var ano = formattedDate.getFullYear();
        var diaFormatado = dia < 10 ? '0' + dia : dia;
        var mesFormatado = mes < 10 ? '0' + mes : mes;
        if (diaEMes) {
            return diaFormatado + '/' + mesFormatado;
        } else {
            return diaFormatado + '/' + mesFormatado + '/' + ano;
        }
    }
    function formatarData1(date, diaEMes = false) {
        var parts = date.split('/');
        var dia = parseInt(parts[0], 10);
        var mes = parseInt(parts[1], 10);
        var diaFormatado = dia < 10 ? '0' + dia : dia;
        var mesFormatado = mes < 10 ? '0' + mes : mes;
        if (diaEMes) {
            return diaFormatado + '/' + mesFormatado;
        } else {
            return diaFormatado + '/' + mesFormatado;
        }
    }
    function atualizarListaNotificacoes(dataEmpresas, dataMembros, dataVisitas) {
        var listaGroup = $('.list-group');
        listaGroup.empty();
        notificationCount = 0;
        if (dataEmpresas && dataEmpresas.notificacoes) {
            dataEmpresas.notificacoes.forEach(function(notificacao) {
                var listItem = $('<a href="#" class="list-group-item list-group-item-action active"></a>');
                listItem.css('background-color', '#8b008b');
                listItem.css('border-color', '#8b008b');
                listItem.css('border-bottom', '2px solid white');
                listItem.append('<h6 class="mb-1"><i class="fa-solid fa-certificate"></i> ' + notificacao.nome + '</h6>');
                var dataFormatada = formatarData(new Date(notificacao.data_certificado));
                listItem.append('<p class="mb-1">Certif. vencendo(ido) em ' + dataFormatada + '</p>');
                listItem.append('<small>Clique para saber mais.</small>');
                listItem.click(function(event) {
                    event.preventDefault();
                    const icone = '<i class="fa-solid fa-certificate"></i> ';
                    const conteudo = `
                        <p style="text-align: justify;">
                            Certificado digital da empresa está vencido(endo) em ${dataFormatada}. Informe ao responsável da empresa sobre a data, a fim de renovar com a contabilidade ou com a nossa parceria!
                        </p>
                        <div class="mt-3">
                            <label>Nova data de vencimento:</label>
                            <div class="input-group">
                                <input type="text" class="form-control datepicker"  id="novaDataCertificado" placeholder="Selecione a data">
                                <button class="btn btn-success" id="salvarDataCertificado">
                                    Salvar
                                </button>
                            </div>
                        </div>
                    `;
                    exibirModal(icone + notificacao.nome + ' - Certificado Digital', conteudo, function() {
                        $("#novaDataCertificado").datepicker({
                            changeMonth: true,
                            changeYear: true,
                            dateFormat: "dd/mm/yy",
                            monthNamesShort: [ "Janeiro", "Fevereiro", "Março", "Abril", "Maio", "Junho", "Julho", "Agosto", "Setembro", "Outubro", "Novembro", "Dezembro" ],
                            dayNamesMin: [ "Do", "2ª", "3ª", "4ª", "5ª", "6ª", "Sá" ],
                            beforeShow: function(input, inst) {
                                setTimeout(function() {
                                    $(inst.dpDiv).css('z-index', 9999);
                                }, 0);
                            }
                        });
                        // Inicializa datepicker (ajuste conforme tua lib)
                        $('#salvarDataCertificado').off('click').on('click', function() {
                            const novaData = $('#novaDataCertificado').val();
                            if (!novaData) {
                                alert('Selecione uma data!');
                                return;
                            }
                            salvarNovaDataCertificado(notificacao.empresa_id, novaData);
                        });
                        $('#marcarComoLidaButton').off('click').on('click', function() {
                            marcarComoLida(listItem);
                        });
                    });
                });
                listaGroup.append(listItem);
                notificationCount++;
            });
        }
        if (dataMembros && dataMembros.notificacoes_aniversarios) {
            dataMembros.notificacoes_aniversarios.forEach(function(notificacao) {
                var listItem = $('<a href="#" class="list-group-item list-group-item-action active"></a>');
                listItem.css('background-color', '#8b008b');
                listItem.css('border-color', '#8b008b');
                listItem.css('border-bottom', '2px solid white');
                listItem.append('<h6 class="mb-1"><i class="fa-solid fa-cake-candles"></i> ' + notificacao.nome + ' - ' + notificacao.empresa + '</h6>');
                var dataAniversario = formatarData1(notificacao.data, true); // Passar true para obter apenas dia e mês
                listItem.append('<p class="mb-1">Estará aniversariando em ' + dataAniversario + '</p>');
                listItem.append('<small>Clique para saber mais.</small>');
                listItem.click(function(event) {
                    event.preventDefault();
                    const icone = '<i class="fa-solid fa-cake-candles"></i> ';
                    const conteudo = `
                        <p style="text-align: justify;">
                            Olá, este cliente estará aniversariando em ${dataAniversario}. Não se esqueça de gerar o Post de aniversariante, enviar para o cliente e postar nos status!
                        </p>
                    `;
                    exibirModal(icone + notificacao.nome + ' - ' + notificacao.empresa, conteudo, function() {
                        $('#marcarComoLidaButton').off('click').on('click', function() {
                            marcarComoLida(listItem);
                        });
                    });
                });
                listaGroup.append(listItem);
                notificationCount++;
            });
        }
        if (dataVisitas && dataVisitas.notificacoes_visitas) {
            dataVisitas.notificacoes_visitas.forEach(function(notificacao) {
                var listItem = $('<a href="#" class="list-group-item list-group-item-action active"></a>');
                listItem.css('background-color', '#8b008b');
                listItem.css('border-color', '#8b008b');
                listItem.css('border-bottom', '2px solid white');
                listItem.append('<h6 class="mb-1"><i class="fa-solid fa-broom"></i> ' + notificacao.empresa_visita + ' - ' + notificacao.cidade_empresa + '</h6>');
                var dataVisita = formatarData1(notificacao.data, false); // Passar true para obter apenas dia e mês
                listItem.append('<p class="mb-1">Limpeza agendada no dia ' + notificacao.data + '</p>');
                listItem.append('<small>Clique para saber mais.</small>');
                listItem.click(function(event) {
                    event.preventDefault();
                    const icone = '<i class="fa-solid fa-broom"></i> ';
                    const conteudo = `
                        <p style="text-align: justify;">
                            Olá, existe uma limpeza agendada no ${notificacao.data}. Favor, organizar um horário ideal para executar a tarefa afim de manter o funcionamento das máquinas ideal!
                        </p>
                    `;
                    exibirModal(icone + notificacao.empresa_visita + ' - ' + notificacao.cidade_empresa, conteudo, function() {
                        $('#marcarComoLidaButton').off('click').on('click', function() {
                            marcarComoLida(listItem);
                        });
                    });
                });
                listaGroup.append(listItem);
                notificationCount++;
            });
        }
        if (listaGroup.children().length > 0) {
        } else {
            listaGroup.hide();
        }
        atualizarQuantidadeNotificacoesNav();
    }
    function exibirModal(titulo, conteudoHtml, callback) {
        var modal = $('#staticBackdrop1');
        modal.find('.modal-title').html(titulo);
        modal.find('.modal-body').html(conteudoHtml); // 👈 trocar text por html
        modal.modal('show');

        if (typeof callback === 'function') {
            callback();
        }
    }
    function salvarNovaDataCertificado(empresaId, novaData) {
        const csrftoken = getCookie('csrftoken');
        $.ajax({
            url: '/empresas/att-dt-cert/',
            method: 'POST',
            headers: {
                'X-CSRFToken': csrftoken
            },
            data: {
                id: empresaId,
                data_certificado: novaData
            },
            success: function() {
                toast(`${ic_verde} Data atualizada com sucesso!`, cor_verde);
                $('#staticBackdrop1').modal('hide');
                $("#loadingModal").modal('show');
                setTimeout(function() {
                    location.reload();
                }, 3000);
            },
            error: function(xhr) {
                console.log(xhr.responseText);
                toast(`${ic_vermelho} Erro ao atualizar data!`, cor_vermelho);
            }
        });
    }
    $(document).on('shown.bs.modal', '[id^="staticBackdrop1"]', function () {
        const dtCertificado = $(this).find('#novaDataCertificado');
        if (dtCertificado.length) {
            if (!dtCertificado.val()) {
                dtCertificado.val(obterDataAtual2());
            }
            dtCertificado.off('input').on('input', function(event) {
                dataFormatada(event);
            });
        }
    });
    function marcarComoLida(listItem) {
        listItem.remove();
        if (notificationCount > 0) {
        }
        atualizarQuantidadeNotificacoesNav();
    }
    function atualizarQuantidadeNotificacoesNav() {
        var notificationCountElement = $('#notification-count');
        if (notificationCount > 0) {
            notificationCountElement.text(notificationCount);
            notificationCountElement.show();
            notificationCountElement.addClass('has-notifications');
            notificationCountElement.css('color', 'red');
        } else {
            notificationCountElement.hide();
            notificationCountElement.text('');
        }
    }
    function atualizarContagemNotificacoes(dataEmpresas, dataMembros, dataVisitas) {
        var totalNotificacoes = 0;
        if (dataEmpresas && dataEmpresas.notificacoes) {
            totalNotificacoes += dataEmpresas.notificacoes.length;
        }
        if (dataMembros && dataMembros.notificacoes_aniversarios) {
            totalNotificacoes += dataMembros.notificacoes_aniversarios.length;
        }
        if (dataVisitas && dataVisitas.notificacoes_visitas) {
            totalNotificacoes += dataVisitas.notificacoes_visitas.length;
        }
        notificationCount = totalNotificacoes;
        var notificationCountElement = $('#notification-count');
        notificationCountElement.text(notificationCount);
        if (notificationCount > 0) {
            notificationCountElement.show();
            $('.notification-count').addClass('has-notifications');
        } else {
            notificationCountElement.hide();
        }
    }
    function carregarDados() {
        $.ajax({
            url: '/empresas/lista_ajax/',
            type: 'GET',
            dataType: 'json',
            success: function(dataEmpresas) {
                $.ajax({
                    url: '/membros/lista_ajax/',
                    type: 'GET',
                    dataType: 'json',
                    success: function(dataMembros) {
                        $.ajax({
                            url: '/visitas/lista_ajax/',
                            type: 'GET',
                            dataType: 'json',
                            success: function(dataVisitas) {
                                atualizarListaNotificacoes(dataEmpresas, dataMembros, dataVisitas);
                                atualizarContagemNotificacoes(dataEmpresas, dataMembros, dataVisitas);
                            },
                            error: function(xhr, status, error) {
                                console.error('Erro ao carregar visitas:', error);
                            }
                        });
                    },
                    error: function(xhr, status, error) {
                        console.error('Erro ao carregar membros:', error);
                    }
                });
            },
            error: function(xhr, status, error) {
                console.error('Erro ao carregar empresas:', error);
            }
        });
        // Evento de clique no ícone de notificação
        $('.notification-icon').click(function(event) {
            var listaGroup = $('.list-group');
            if (notificationCount > 0) {
                listaGroup.toggle();
            } else {
                listaGroup.hide();
            }
            event.stopPropagation();
        });
        // Fechar lista ao clicar fora
        $(document).click(function(event) {
            var listaGroup = $('.list-group');
            var notificationIcon = $('.notification-icon');
            if (!listaGroup.is(event.target) && listaGroup.has(event.target).length === 0 &&
                !notificationIcon.is(event.target) && notificationIcon.has(event.target).length === 0 &&
                !$(event.target).hasClass('btn-close') && !$(event.target).hasClass('btn-secondary')) {
                listaGroup.hide();
            }
        });
    }
    $(document).ready(function() {
        carregarDados();
    });
    // DatePicker
    $( function() {
      $("#data, #id_dt_emi, #id_dt_venc, #id_data_certificado, #id_data_emissao, #id_data_emissao1, #id_data_entrega, #data_inicio1, #data_fim1, #id_data_nascimento_administrador, #id_data_nascimento, #id_data_doc, #id_data_prop, #id_data_aniversario, #id_dt_visita, #id_px_visita, #dtVisita, #pxVisita").datepicker({
        changeMonth: true,
        changeYear: true,
        dateFormat: "dd/mm/yy",
        monthNamesShort: [ "Janeiro", "Fevereiro", "Março", "Abril", "Maio", "Junho", "Julho", "Agosto", "Setembro", "Outubro", "Novembro", "Dezembro" ],
        dayNamesMin: [ "Do", "2ª", "3ª", "4ª", "5ª", "6ª", "Sá" ]});
      $("#data_inicio, #data_fim, #dt_inicio, #dt_fim").datepicker({
        changeMonth: true,
        changeYear: true,
        dateFormat: "dd-mm-yy",
        monthNamesShort: [ "Janeiro", "Fevereiro", "Março", "Abril", "Maio", "Junho", "Julho", "Agosto", "Setembro", "Outubro", "Novembro", "Dezembro" ],
        dayNamesMin: [ "Do", "2ª", "3ª", "4ª", "5ª", "6ª", "Sá" ]});});
    // Função de foco
    idNome.focus();
    idSistema.focus();
    campoAtividade.focus();
    idNomeComputador.focus();
    $('#id_serial, #id_nome_empresa, #id_nome_emp').focus();
    // Campos de filtros
    $(searchBtn).on('click', function() {
        searchForm.submit();});
    $('#numSistema-btn').on('click', function() {
        $('#numSistema-form').submit();});
    $(filterOS).change(function() {
        var filter = $(this).val();
        window.location.href = OSUrl + '?filter=' + filter;});
    $(filtroAniversario).change(function() {
        var filter = $(this).val();
        window.location.href = MembroUrl + '?filter=' + filter;});
    // Função de carregamento do modal
    $('#loadingModal').modal({
        keyboard: true,
        backdrop: 'static'});
    function normalize(text) {
      return text.normalize("NFD").replace(/[\u0300-\u036f]/g, "");}
    $('#id_nome_cliente, #id_cliente').select2({
      placeholder: 'Selecione um cliente',
      allowClear: true,
      minimumInputLength: 1,
      language: {
        inputTooShort: function() {
          return 'Por favor, insira 1 ou mais caracteres';
        },
        noResults: function() {
          return 'Nenhum resultado encontrado';
        },
        searching: function() {
          return 'Procurando...';
        }
      },
      ajax: {
        url: '/membros/lista_ajax/',
        dataType: 'json',
        delay: 250,
        processResults: function(data, params) {
          var query = normalize(params.term).toLowerCase();
          var filteredData = $.grep(data.membros, function(membro) {
            return normalize(membro.nome).toLowerCase().indexOf(query) > -1 || membro.id.toString().indexOf(query) > -1;
          });
          return {
            results: filteredData.map(function(membro) {
              var texto = membro.nome.replace(
                new RegExp('(' + membro.nome + ')', 'gi'),
                '$1'
              );
              return {
                id: membro.id,
                text: texto
              };
            })
          };
        },
        cache: true
      },
      escapeMarkup: function(markup) {
        return markup;
      }});
    $('#id_empresa_cliente, #id_empresa_tit, #id_nome_emp_cli, #emp, #id_emp, #id_cli, #id_empresa1').select2({
        placeholder: 'Selecione uma empresa',
        allowClear: true,
        minimumInputLength: 1,
        language: {
            inputTooShort: function() {
                return 'Por favor, insira 1 ou mais caracteres';
            },
            noResults: function() {
                return 'Nenhum resultado encontrado';
            },
            searching: function() {
                return 'Procurando...';
            }
        },
        ajax: {
            url: '/empresas/lista_ajax/',
            dataType: 'json',
            delay: 250,
            processResults: function(data, params) {
                var query = normalize(params.term).toLowerCase();
                var filteredData = $.grep(data.empresas, function(empresa) {
                    return (normalize(empresa.nome).toLowerCase().indexOf(query) > -1 ||
                            empresa.id.toString().indexOf(query) > -1 ||
                            empresa.id_sistema.toString().indexOf(query) > -1) &&
                            (empresa.situacao === 'Ativo' || empresa.situacao === 'Rillsoft');  // Filtra apenas empresas com "Ativo"
                });
                return {
                    results: filteredData.map(function(empresa) {
                        return {
                            id: empresa.id,
                            text: empresa.id_sistema + " - " + empresa.nome
                        };
                    })
                };
            },
            cache: true
        },
        escapeMarkup: function(markup) {
            return markup;
        }
    });
    $('#nome_emp_cli').select2({
        placeholder: 'Selecione uma empresa',
        allowClear: true,
        minimumInputLength: 1,
        dropdownParent: $('#updateModal'),  // Isso garante que o dropdown seja filho do modal
        language: {
            inputTooShort: function() {
                return 'Por favor, insira 1 ou mais caracteres';
            },
            noResults: function() {
                return 'Nenhum resultado encontrado';
            },
            searching: function() {
                return 'Procurando...';
            }
        },
        ajax: {
            url: '/empresas/lista_ajax/',
            dataType: 'json',
            delay: 250,
            processResults: function(data, params) {
                var query = normalize(params.term).toLowerCase();
                var filteredData = $.grep(data.empresas, function(empresa) {
                    return (normalize(empresa.nome).toLowerCase().indexOf(query) > -1 ||
                            empresa.id.toString().indexOf(query) > -1 ||
                            empresa.id_sistema.toString().indexOf(query) > -1) &&
                            (empresa.situacao === 'Ativo' || empresa.situacao === 'Rillsoft');  // Filtra apenas empresas com "Ativo"
                });
                return {
                    results: filteredData.map(function(empresa) {
                        return {
                            id: empresa.id,
                            text: empresa.id_sistema + " - " + empresa.nome
                        };
                    })
                };
            },
            cache: true
        },
        escapeMarkup: function(markup) {
            return markup;
        }
    });

    $('#id_colaborador').select2({
        placeholder: 'Selecione um colaborador',
        allowClear: true
    });
    $('#id_colaboradores').select2({
        placeholder: 'Selecione um ou mais colaboradores',
        allowClear: true
    });
    $('#id_sistema').select2({
        placeholder: 'Selecione um sistema',
        allowClear: true
    });
    $('#id_dia_vencimento, #dia_vencimento, #vencimento, #venc_emp').select2({
        placeholder: 'Selecione uma data',
        allowClear: true
    });
    $('#id_estado_civil').select2({
        placeholder: 'Selecione uma opção',
        allowClear: true
    });
    // Funções referentes aos formulários de cadastro e edição
    $(openModalBtn).on('focus', function() {
       isCriarBtnFocused = true;});
    $(openModalBtn).on('blur', function() {
       isCriarBtnFocused = false;});
    $(voltarBtn).on('focus', function() {
       isVoltarBtnFocused = true;});
    $(voltarBtn).on('blur', function() {
       isVoltarBtnFocused = false;});
    $('#createForm').on('keydown', function(e) {
      if (e.key === 'Enter') {
        if (isCriarBtnFocused || isVoltarBtnFocused) {
          // Abrir o modal se o botão "Criar" estiver focado
          $('#staticBackdrop').modal('show');
        } else {
          e.returnValue=false;
          e.cancel = true;
          // Prevenir o envio do formulário
          e.stopPropagation();
        }
      }});
    $('.formularios').on('keydown', function(e) {
        if (e.key === 'Enter') {
            e.preventDefault();
        }
    });
    // Animação alert e progress bar
    var $alert = $('.alert');
    var $progressBar = $('.progress-bar');
    var tempoExibicao = 5000;
    var diminuirProgresso = function () {
        var inicio = new Date().getTime();
        var animacao = function () {
            var agora = new Date().getTime();
            var decorrido = agora - inicio;
            var progresso = 100 - (decorrido / tempoExibicao) * 100;
            $progressBar.width(progresso + '%');
            if (progresso > -10) {
                requestAnimationFrame(animacao);
            } else {
                $alert.hide();
            }
        };
        animacao();};
    diminuirProgresso();
    var tempoExibicaoModal = 3000;
    var fecharModal = function () {
        $('#loadingModal').modal('hide');};
    setTimeout(fecharModal, tempoExibicaoModal);
    setTimeout(function() {
        $('#loadingModal').modal('hide');
    }, 2000);
    // Define a data atual no campo de entrada de data
    function obterDataAtual() {
        const dataAtual = new Date();
        const ano = dataAtual.getFullYear();
        let mes = (dataAtual.getMonth() + 1).toString().padStart(2, '0'); // Adiciona zero à esquerda, se necessário
        let dia = dataAtual.getDate().toString().padStart(2, '0'); // Adiciona zero à esquerda, se necessário
        return `${dia}-${mes}-${ano}`;}
    if ($('#data_inicio, #data_fim, #dt_inicio, #dt_fim').val() === "") {
        $('#data_inicio, #data_fim, #dt_inicio, #dt_fim').val(obterDataAtual());
    }
    function MesAnoAtual() {
        const mesAnoAtual = new Date();
        const ano = mesAnoAtual.getFullYear();
        let mes = (mesAnoAtual.getMonth() + 1).toString().padStart(2, '0'); // Adiciona zero à esquerda, se necessário
        return `${mes}${ano}-`;}
    if ($('#id_num_prop').val() === "") {
        $('#id_num_prop').val(MesAnoAtual());
    }
    function obterDataAtual2() {
        const dataAtual = new Date();
        const ano = dataAtual.getFullYear();
        let mes = (dataAtual.getMonth() + 1).toString().padStart(2, '0'); // Adiciona zero à esquerda, se necessário
        let dia = dataAtual.getDate().toString().padStart(2, '0'); // Adiciona zero à esquerda, se necessário
        return `${dia}/${mes}/${ano}`;}
    if ($('#novaDataCertificado, #data, #id_dt_emi, #id_data_aniversario, #id_data_emissao, #data_inicio1, #data_fim1, #id_data_doc, #id_data_prop, #id_dt_visita, #dtVisita').val() === "") {
        $('#novaDataCertificado, #data, #id_dt_emi, #id_data_aniversario, #id_data_emissao, #data_inicio1, #data_fim1, #id_data_doc, #id_data_prop, #id_dt_visita, #dtVisita').val(obterDataAtual2());
    }
    function adicionar90Dias(dataString) {
        // Converte a string da data no formato "DD/MM/AAAA" para um objeto Date
        const [dia, mes, ano] = dataString.split('/').map(Number);
        const data = new Date(ano, mes - 1, dia);
        // Adiciona 90 dias
        data.setDate(data.getDate() + 92);
        // Formata a nova data para "DD/MM/AAAA"
        const novoDia = data.getDate().toString().padStart(2, '0');
        const novoMes = (data.getMonth() + 1).toString().padStart(2, '0');
        const novoAno = data.getFullYear();
        return `${novoDia}/${novoMes}/${novoAno}`;
    }
    // Inicializa o campo "dt_visita" com a data atual, se estiver vazio
    if ($('#id_dt_visita, #dtVisita').val() === "") {
        $('#id_dt_visita, #dtVisita').val(obterDataAtual2());
    }
    // Preenche o campo "px_visita" com base no valor inicial de "dt_visita"
    const dataVisitaInicial = $('#id_dt_visita, #dtVisita').val();
    if (dataVisitaInicial) {
        $('#id_px_visita, #pxVisita').val(adicionar90Dias(dataVisitaInicial));
    }
    // Atualiza "px_visita" sempre que "dt_visita" for alterado
    $('#id_dt_visita, #dtVisita').on('change', function () {
        const dataVisita = $(this).val(); // Obtém o valor do campo "dt_visita"
        if (dataVisita) {
            const novaDataPxVisita = adicionar90Dias(dataVisita); // Calcula a nova data
            $('#id_px_visita, #pxVisita').val(novaDataPxVisita); // Define o valor no campo "px_visita"
        }
    });
    function adicionar30Dias(dataString) {
        // Converte a string da data no formato "DD/MM/AAAA" para um objeto Date
        const [dia, mes, ano] = dataString.split('/').map(Number);
        const data = new Date(ano, mes - 1, dia);
        // Adiciona 30 dias
        data.setDate(data.getDate() + 31);
        // Formata a nova data para "DD/MM/AAAA"
        const novoDia = data.getDate().toString().padStart(2, '0');
        const novoMes = (data.getMonth() + 1).toString().padStart(2, '0');
        const novoAno = data.getFullYear();
        return `${novoDia}/${novoMes}/${novoAno}`;
    }
    // Inicializa o campo "dt_visita" com a data atual, se estiver vazio
    if ($('#id_dt_emi, #dt_emi').val() === "") {
        $('#id_dt_emi, #dt_emi').val(obterDataAtual2());
    }
    // Preenche o campo "px_visita" com base no valor inicial de "dt_visita"
    const dataEmissaoInicial = $('#id_dt_emi, #dt_emi').val();
    if (dataEmissaoInicial) {
        $('#id_dt_venc, #dt_venc').val(adicionar30Dias(dataEmissaoInicial));
    }
    // Atualiza "px_visita" sempre que "dt_visita" for alterado
    $('#id_dt_emi, #dt_emi').on('change', function () {
        const dataEmissao = $(this).val(); // Obtém o valor do campo "dt_visita"
        if (dataEmissao) {
            const novaDataVenc = adicionar30Dias(dataEmissao); // Calcula a nova data
            $('#id_dt_venc, #dt_venc').val(novaDataVenc); // Define o valor no campo "px_visita"
        }
    });
    if ($('#id_qtd_fil, #id_qtd_ass').val() === "") {
        $('#id_qtd_fil, #id_qtd_ass').val('1');
    }
    if ($('#id_qtd_usu').val() === "") {
        $('#id_qtd_usu').val('3');
    }
    if ($('#id_servico').val() === "") {
        $('#id_servico').val('MANUTENÇÃO PREVENTIVA');
    }
    function obterDataHoraAtual() {
        const dataAtual = new Date();
        const ano = dataAtual.getFullYear();
        let mes = (dataAtual.getMonth() + 1).toString().padStart(2, '0'); // Adiciona zero à esquerda, se necessário
        let dia = dataAtual.getDate().toString().padStart(2, '0'); // Adiciona zero à esquerda, se necessário
        let hora = dataAtual.getHours().toString().padStart(2, '0');
        let minuto = dataAtual.getMinutes().toString().padStart(2, '0');
        return `${ano}${mes}${dia}${hora}${minuto}`;
    }
    if ($('#id_protocolo').val() === "") {
        $('#id_protocolo').val(obterDataHoraAtual());}
    //Propostas
    if ($('#id_empresa').val() === "") {
        $('#id_empresa').val("ALLIAN SISTEMAS");}
    if ($('#id_desc_imp').val() === "") {
        $('#id_desc_imp').val("IMPLANTAÇÃO/TREINAMENTO");}
    if ($('#id_desc_ass').val() === "") {
        $('#id_desc_ass').val("ASSESSORIA MENSAL");}
    if ($('#id_cidade').val() === "") {
        $('#id_cidade').val("CAPITÃO POÇO");}
    // Define a máscara de telefone
    const phoneMask = (value) => {
        if (!value) return "";
        value = value.replace(/\D/g, ""); // Remove todos os caracteres não numéricos
        // Adiciona parênteses ao inserir os dígitos do DDD
        if (value.length > 2) {
            value = value.replace(/^(\d{2})(\d*)/, "($1) $2");
        } else if (value.length > 0) {
            value = `(${value}`;
        }
        // Insere o hífen após o 7º dígito, mantendo a posição fixa
        if (value.length > 9) {
            value = value.replace(/(\(\d{3}\)) (\d{5})(\d)/, "$1 $2-$3");
        }
        // Formata números com 11 dígitos (XX) XXXXX-XXXX
        if (value.length > 10) {
            value = value.replace(/(\(\d{2}\)) (\d{5})(\d{4})/, "$1 $2-$3");
        } else {
            // Formata números com 10 dígitos
            value = value.replace(/(\(\d{2}\)) (\d{4})(\d{4})/, "$1 $2-$3");
        }
        return value;
    };
    $("#id_telefone, #id_fone, #id_tel, #id_contato_administrador").on("input", function () {
        const cursorPos = this.selectionStart;
        const rawValue = $(this).val().replace(/\D/g, "");
        const formattedValue = phoneMask(rawValue);
        $(this).val(formattedValue);
        // Ajusta a posição do cursor após a formatação
        const diff = formattedValue.length - rawValue.length;
        const newCursorPos = cursorPos + (diff > 0 ? diff : 0);
        this.setSelectionRange(newCursorPos, newCursorPos);
    });
    const cnpjFormatado = (event) => {
        let input = event.target;
        input.value = cnpjMask(input.value);
    };
    const cnpjMask = (value) => {
        if (!value) return "";
        value = value.replace(/\D/g, ''); // Remove todos os caracteres não numéricos
        value = value.replace(/^(\d{2})(\d)/, "$1.$2"); // Insere o primeiro ponto
        value = value.replace(/^(\d{2})\.(\d{3})(\d)/, "$1.$2.$3"); // Insere o segundo ponto
        value = value.replace(/\.(\d{3})(\d)/, ".$1/$2"); // Insere a barra
        value = value.replace(/(\d{4})(\d)/, "$1-$2"); // Insere o hífen
        return value;
    };
    $('#id_cnpj').on('input', function(event) {
        cnpjFormatado(event);
    });
    const cepFormatado = (event) => {
        let input = event.target;
        input.value = cepMask(input.value);
    };
    const cepMask = (value) => {
        if (!value) return "";
        value = value.replace(/\D/g, '');
        value = value.replace(/^(\d{5})(\d)/, '$1-$2');
        return value;
    };
    $('#id_cep_administrador, #id_cep').on('input', function(event) {
        cepFormatado(event);
    });
    const cpfFormatado = (event) => {
        let input = event.target;
        input.value = cpfMask(input.value);
    };
    const cpfMask = (value) => {
        if (!value) return "";
        value = value.replace(/\D/g, ''); // Remove todos os caracteres não numéricos
        value = value.replace(/(\d{3})(\d)/, '$1.$2'); // Insere o primeiro ponto
        value = value.replace(/(\d{3})(\d)/, '$1.$2'); // Insere o segundo ponto
        value = value.replace(/(\d{3})(\d{1,2})$/, '$1-$2'); // Insere o traço antes dos dois últimos dígitos
        return value;
    };
    $('#id_cpf_administrador, #id_cpf').on('input', function(event) {
        cpfFormatado(event);
    });
    const dataFormatada = (event) => {
        let input = event.target;
        input.value = dataMask(input.value);
    };
    const dataMask = (value) => {
        if (!value) return "";
        value = value.replace(/\D/g, ''); // Remove todos os caracteres não numéricos
        value = value.replace(/(\d{2})(\d)/, '$1/$2'); // Insere a primeira barra
        value = value.replace(/(\d{2})(\d)/, '$1/$2'); // Insere a segunda barra
        return value.substring(0, 10); // Limita o tamanho para 10 caracteres (dd/mm/aaaa)
    };
    $('#novaDataCertificado, #data, #id_dt_emi, #id_dt_venc, #id_data_aniversario, #id_data_prop, #id_data_certificado, #id_data_nascimento, #id_data_nascimento_administrador, #data_inicio1, #data_fim1, #id_data_emissao, #id_data_entrega, #id_dt_visita, #id_px_visita, #dtVisita, #pxVisita').on('input', function(event) {
        dataFormatada(event);
    });
    const dataFormatada1 = (event) => {
        let input = event.target;
        input.value = dataMask1(input.value);
    };
    const dataMask1 = (value) => {
        if (!value) return "";
        value = value.replace(/\D/g, ''); // Remove todos os caracteres não numéricos
        value = value.replace(/(\d{2})(\d)/, '$1-$2'); // Insere o primeiro hifen
        value = value.replace(/(\d{2})(\d)/, '$1-$2'); // Insere o segundo hifen
        return value.substring(0, 10); // Limita o tamanho para 10 caracteres (dd-mm-aaaa)
    };
    $('#id_data_realizacao, #data_inicio, #data_fim').on('input', function(event) {
        dataFormatada1(event);
    });
    // Função para formatar números
    let selectors = '#id_valor_instalacao, #id_valor_assessoria, #id_vl_imp, #id_vl_parc, #id_dsct_imp, #id_vl_fin_imp, #id_vl_ass, #id_dsct_ass, #id_vl_fin_ass, .valor_os';
    // Inicializa todos os inputs com "0,00"
    $(selectors).each(function() {
        if (!$(this).val()) {
            $(this).val("0,00");
        }
    });
    // Função para formatar a entrada de moeda
    function formatCurrency(input) {
        let value = input.value.replace(/\D/g, ''); // Remove todos os caracteres não numéricos
        let formattedValue = (parseFloat(value) / 100).toFixed(2).replace('.', ',').replace(/\B(?=(\d{3})+(?!\d))/g, '.'); // Adiciona pontos como separadores de milhar
        input.value = formattedValue;
    }
    // Aplica a formatação ao digitar
    $(selectors).on('input', function(event) {
        formatCurrency(event.target);
    });
    // Verifica o foco no campo para garantir que ele não fique vazio
    $(selectors).on('focus', function(event) {
        let input = event.target;
        if (input.value === "0,00") {
            input.value = "0,00";
        }
    });
    // Função para subtrair valores e atualizar o campo de valor final
    function updateFinalValue1() {
        let vl_ass = parseFloat($('#id_vl_ass').val().replace(/\./g, '').replace(',', '.')) || 0;
        let dsct_ass = parseFloat($('#id_dsct_ass').val().replace(/\./g, '').replace(',', '.')) || 0;
        let vl_final = vl_ass - dsct_ass;
        $('#id_vl_fin_ass').val(vl_final.toFixed(2).replace('.', ',').replace(/\B(?=(\d{3})+(?!\d))/g, '.'));
    }
    // Atualiza o valor final ao modificar os campos de entrada
    $('#id_vl_ass, #id_dsct_ass').on('input', function(event) {
        updateFinalValue1();
    });
    function updateFinalValue() {
        let vl_imp = parseFloat($('#id_vl_imp').val().replace(/\./g, '').replace(',', '.')) || 0;
        let dsct_imp = parseFloat($('#id_dsct_imp').val().replace(/\./g, '').replace(',', '.')) || 0;
        let vl_final = vl_imp - dsct_imp;
        $('#id_vl_fin_imp').val(vl_final.toFixed(2).replace('.', ',').replace(/\B(?=(\d{3})+(?!\d))/g, '.'));
    }
    // Atualiza o valor final ao modificar os campos de entrada
    $('#id_vl_imp, #id_dsct_imp').on('input', function(event) {
        updateFinalValue();
    });
    const campoData = $('#id_data_aniversario');
    const campoDataAniversario = $('#id_id_data_aniversario');
    campoData.on('input', function () {
        campoDataAniversario.val(campoData.val());});
    // Função para formatar a data de "DD-MM-YYYY" para "YYYY-MM-DD"
    function formatarDataParaBackend(dataInput) {
      const partes = dataInput.split('-');
      return `${partes[2]}-${partes[1]}-${partes[0]}`;}
    $(dataBtn).on('click', function() {
      const dataInput = $('#data_inicio, #data_fim').val();
      dataForm.submit();});
    $(dataBtnOS).on('click', function() {
      dataForm.submit();});
     $(dataBtnMembro).on('click', function() {
      dataForm.submit();});
    const dataPesquisaInput = $("#data_pesquisa");
    // Obtenha a data atual no formato correto para o campo de entrada de data
    const today = new Date().toISOString().slice(0, 10);
    // Defina o valor do campo de entrada para a data atual
    dataPesquisaInput.val(today);
});