$(document).ready(function() {
    // Variáveis
    var EmpresaUrl = 'https://allian.pythonanywhere.com/empresas/lista/';
    var MembroUrl = 'https://allian.pythonanywhere.com/membros/lista/';
    var TarefaUrl = 'https://allian.pythonanywhere.com/tarefas/lista/';
    var OSUrl = 'https://allian.pythonanywhere.com/os/lista/';
    var deleteBtn = $('.delete-btn');
    var searchBtn = $('#search-btn');
    var searchForm = $('#search-form');
    var dataBtn     = $('#data-btn');
    var dataBtnMembro     = $('#data-btn-membro');
    var dataBtnOS     = $('#data-btn-os');
    var dataForm    = $('#data-form');
    var filter      = $('#filter');
    var filterEmpresa = $('#filter1');
    var filterOS      = $('#filterOS');
    var filtroAniversario = $('#filtro_aniversario');
    var confirmBtn = $('#confirmBtn');
    var btnRecusa = $('#btnRecusa');
    var form = $('#createForm');
    var openModalBtn = $('#openModalBtn');
    var voltarBtn = $('#voltarBtn');
    var nomeField = $('#div_id_nome');
    var dataAniversarioField = $('#div_id_data_aniversario');
    var nomeComputadorField = $('#div_id_nome_computador');
    var numeroAnyDeskField = $('#div_id_numero_anydesk');
    var idNome = $('#id_nome');
    var idSistema = $('#id_id_sistema');
    var campoAtividade = $('#id_atividade');
    var idNomeComputador = $('#id_nome_computador');
    var admin = $('#div_id_administrador');
    var numSistemaBtn = $('numSistema-btn')
    var numSistemaForm = $('numSistema-form');
    var numSistema     = $('numSistema');
    var idProtocolo = $('#id_protocolo');
    var idSerial = $('#id_serial');
    var idDataEmissao = $('#id_data_emissao');
    var idDataEntrega = $('#id_data_entrega');
    var idTelefone = $('#id_telefone');
    var idDescricao = $('#id_descricao');
    var idDefeito = $('#id_defeito');
    var idSolucao = $('#id_solucao');
    var idItens = $('#id_itens');
    //TESTE
    //Função do modal em Lista - Tarefas
    $('#colaborador_select').select2({
        placeholder: 'Selecione um colaborador',
        allowClear: true
    });

    $('#select-all').on('click', function() {
        var checkboxes = $('input[name="tarefas"]');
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
        var tarefaIds = selectedCheckboxes.map(function() {
            return this.value;
        }).get();

        var container = $('#tarefas-hidden-container');
        container.empty();

        $.each(tarefaIds, function(index, id) {
            var input = $('<input>').attr({
                type: 'hidden',
                name: 'tarefas',
                value: id
            });
            container.append(input);
        });

        $('#selected-count').text(tarefaIds.length);
    });
    // Consulta de dados da empresa
    $('#id_cnpj').on('blur', function(e) {
        let cnpj = $(this).val().replace(/\D/g, ''); // Remove todos os caracteres não numéricos
        console.log(cnpj);

        // Mostrar o modal de carregamento
        $('#loadingModal').modal('show');

        fetch(`https://brasilapi.com.br/api/cnpj/v1/${cnpj}`)
            .then((response) => response.json())
            .then(data => {
                console.log(data);
                $('#id_inscricao_estadual').val(data.inscricao_estadual || "");
                $('#id_razao_social').val(data.razao_social || ""); // Ajuste conforme a resposta da API
                $('#id_nome').val(data.nome_fantasia || "");
                $('#id_cep').val((data.cep || "").replace(/^(\d{5})(\d{3})$/, '$1-$2'));
                $('#id_endereco').val(data.descricao_tipo_de_logradouro + " " + data.logradouro || "");
                $('#id_numero').val(data.numero || "");
                $('#id_bairro').val(data.bairro || "");
                $('#id_cidade').val(data.municipio || "");
                $('#id_estado').val(data.uf || "");
                $('#id_fone').val(phoneMask(data.ddd_telefone_1 || ""));
                $('#id_email').val(data.email || "");
            })
            .catch(error => console.error('Error fetching data:', error))
            .finally(() => {
                // Ocultar o modal de carregamento
                $('#loadingModal').modal('hide');
            });
    });

    function listen() {
        const options = {
            method: "GET",
            mode: "cors",
            caches: "default"
        };

        $('#id_cep_administrador').on('blur', function(e) {
            let cep = $(this).val();
            console.log(cep);
            let search = cep.replace("-", "");

            // Mostrar o modal de carregamento
            $('#loadingModal').modal('show');

            fetch(`https://viacep.com.br/ws/${search}/json/`, options)
                .then((response) => response.json())
                .then(data => {
                    console.log(data);
                    $('#id_endereco_administrador').val(data.logradouro || "");
                    $('#id_numero_administrador').val(data.numero || "");
                    $('#id_bairro_administrador').val(data.bairro || "");
                    $('#id_cidade_administrador').val(data.localidade || "");
                    $('#id_estado_administrador').val(data.uf || "");
                })
                .catch(error => console.error('Error fetching data:', error))
                .finally(() => {
                    // Ocultar o modal de carregamento
                    $('#loadingModal').modal('hide');
                });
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
        console.log(json);
    }

    function init() {
        listen();
    }

    $(document).ready(function() {
        init();
    });


    // Seções dos Botões
    var empresaSecao = $('#empresa');
    var administradorSecao = $('#administrador');
    function hideAllSections() {
        $('.form-section').hide();
    }
    function updateButtonStyle(activeBtn, btn1) {
        activeBtn.addClass('btn-ativo').removeClass('btn-inativo');
        btn1.removeClass('btn-ativo btn-inativo');
    }
    function showSection(sectionId, activeBtn, btn1) {
        hideAllSections();
        $('#' + sectionId).show();
        updateButtonStyle(activeBtn, btn1);
    }
    hideAllSections();
    $(empresaSecao).show();
    const empresaBtn = $('#empresaBtn');
    const administradorBtn = $('#administradorBtn');
    $(empresaBtn).on('click', function() {
        showSection('empresa', empresaBtn, administradorBtn);
    });
    $(administradorBtn).on('click', function() {
        showSection('administrador', administradorBtn, empresaBtn);
    });
    showSection('empresa', empresaBtn, administradorBtn);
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
                $('#detalhesModalLabel').html(
                    '<strong>Detalhes da Ordem de Serviço Nº ' + response.id +'</strong>');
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
                       '<div class="col-md-3"><strong>Telefone:</strong> <input class="form-control" value="' + response.telefone + '" disabled="disabled"></div>' +
                    '</div><hr>' +
                    '<div class="row">' +
                       '<div class="col-md-3"><strong>Descrição:</strong> <input class="form-control" value="' + response.descricao + '" disabled="disabled"></div>' +
                       '<div class="col-md-6"><strong>Defeito:</strong> <input class="form-control" value="' + response.defeito + '" disabled="disabled"></div>' +
                       '<div class="col-md-3"><strong>Colaborador:</strong> <input class="form-control" value="' + response.colaborador + '" disabled="disabled"></div>' +
                    '</div>' +
                    '<div class="row">' +
                       '<div class="col-md-5"><strong>Ação Realizada:</strong> <input class="form-control" value="' + response.solucao + '" disabled="disabled"></div>' +
                       '<div class="col-md-7"><strong>Itens Utilizados:</strong> <input class="form-control" value="' + response.itens + '" disabled="disabled"></div>' +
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
        var dia = formattedDate.getDate() + 1;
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

    function atualizarListaNotificacoes(dataEmpresas, dataMembros) {
        var listaGroup = $('.list-group');
        listaGroup.empty();
        notificationCount = 0;

        if (dataEmpresas && dataEmpresas.notificacoes) {
            dataEmpresas.notificacoes.forEach(function(notificacao) {
                var listItem = $('<a href="#" class="list-group-item list-group-item-action active"></a>');
                listItem.append('<h5 class="mb-1"><i class="fa-solid fa-certificate"></i> ' + notificacao.nome + '</h5>');
                var dataFormatada = formatarData(new Date(notificacao.data_certificado));
                listItem.append('<p class="mb-1">Certif. vencendo(ido) em ' + dataFormatada + '</p>');
                listItem.append('<small>Clique para saber mais.</small>');
                listItem.click(function(event) {
                    event.preventDefault();
                    exibirModal('Empresa:  ' + notificacao.nome,
                        'Certificado digital da empresa está vencido(endo) em ' + dataFormatada +
                        '. Informe ao responsável da empresa sobre a data, a fim de renovar com a contabilidade ' +
                        'ou com a equipe de suporte do sistema!', function() {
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
                listItem.append('<h5 class="mb-1"><i class="fa-solid fa-cake-candles"></i> ' + notificacao.nome + ' - ' + notificacao.empresa + '</h5>');
                var dataAniversario = formatarData1(notificacao.data, true); // Passar true para obter apenas dia e mês
                listItem.append('<p class="mb-1">Estará aniversariando em ' + dataAniversario + '</p>');
                listItem.append('<small>Clique para saber mais.</small>');
                listItem.click(function(event) {
                    event.preventDefault();
                    exibirModal(notificacao.nome + ' - ' + notificacao.empresa,
                        'Olá, este cliente estará aniversariando em ' + dataAniversario +
                        '. Não se esqueça de gerar o Flyer de aniversariante, enviar para o cliente ' +
                        'e postar nos status!', function() {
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

    function exibirModal(titulo, descricao, callback) {
        var modal = $('#staticBackdrop1');
        modal.find('.modal-title').text(titulo);
        modal.find('.modal-body').text(descricao);
        modal.modal('show');
        if (typeof callback === 'function') {
            callback();
        }
    }

    function marcarComoLida(listItem) {
        var modal = $('#staticBackdrop1');
        listItem.remove();
        if (notificationCount > 0) {
        }
        atualizarQuantidadeNotificacoesNav();
    }

    function formatDate(date) {
        return date.toLocaleDateString();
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

    function atualizarContagemNotificacoes(dataEmpresas, dataMembros) {
        var totalNotificacoes = 0;
        if (dataEmpresas && dataEmpresas.notificacoes) {
            totalNotificacoes += dataEmpresas.notificacoes.length;
        }
        if (dataMembros && dataMembros.notificacoes_aniversarios) {
            totalNotificacoes += dataMembros.notificacoes_aniversarios.length;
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
                        atualizarListaNotificacoes(dataEmpresas, dataMembros);
                        atualizarContagemNotificacoes(dataEmpresas, dataMembros);

                        $(document).click(function(event) {
                            var listaGroup = $('.list-group');
                            var notificationIcon = $('.notification-icon');

                            if (!listaGroup.is(event.target) && listaGroup.has(event.target).length === 0 &&
                                !notificationIcon.is(event.target) && notificationIcon.has(event.target).length === 0 &&
                                !$(event.target).hasClass('btn-close') && !$(event.target).hasClass('btn-secondary')) {
                                listaGroup.hide();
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

        $('.notification-icon').click(function(event) {
            var listaGroup = $('.list-group');
            if (notificationCount > 0) {
                listaGroup.toggle();
            } else {
                listaGroup.hide();
            }
            event.stopPropagation();
        });
    }

    $(document).ready(function() {
        carregarDados();
    });
    // DatePicker
    $( function() {
      $("#data, #id_data_certificado, #id_data_emissao, #id_data_emissao1, #id_data_entrega, #data_inicio1, #data_fim1, #id_data_nascimento_administrador, #id_data_nascimento, #id_data_doc, #id_data_prop, #id_data_aniversario").datepicker({
        changeMonth: true,
        changeYear: true,
        dateFormat: "dd/mm/yy",
        monthNamesShort: [ "Janeiro", "Fevereiro", "Março", "Abril", "Maio", "Junho", "Julho", "Agosto", "Setembro", "Outubro", "Novembro", "Dezembro" ],
        dayNamesMin: [ "Do", "2ª", "3ª", "4ª", "5ª", "6ª", "Sá" ]});
      $("#data_inicio, #data_fim").datepicker({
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
    // Funções de deletar
    $(deleteBtn).on('click', function(e) {
        e.preventDefault();
        var delLink = $(this).attr('href');
        var result = confirm('Você confirma a EXCLUSÃO?');
        if(result) {
            window.location.href = delLink;}});
    // Campos de filtros
    $(searchBtn).on('click', function() {
        searchForm.submit();});
    $('#numSistema-btn').on('click', function() {
        $('#numSistema-form').submit();});
    $(filter).change(function() {
        var filter = $(this).val();
        window.location.href = TarefaUrl + '?filter=' + filter;});
    $(filterEmpresa).change(function() {
        var filter = $(this).val();
        window.location.href = EmpresaUrl + '?filter1=' + filter;
    });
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
                '<strong>$1</strong>'
              )  + ' - <strong> ' + membro.nome_empresa + '</strong>';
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
    $('#id_empresa_cliente, #id_nome_emp_cli').select2({
      placeholder: 'Selecione uma empresa',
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
            return normalize(empresa.nome).toLowerCase().indexOf(query) > -1 || empresa.id.toString().indexOf(query) > -1 || empresa.id_sistema.toString().indexOf(query) > -1;
          });
          return {
            results: filteredData.map(function(empresa) {
              return {
                id: empresa.id,
                text: '<strong>' + empresa.nome + '</strong>'
              };
            })
          };
        },
        cache: true
      },
      escapeMarkup: function(markup) {
        return markup;
      }});
    $('#nome_emp_cli').select2({
        placeholder: 'Selecione uma empresa',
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
                    return normalize(empresa.nome).toLowerCase().indexOf(query) > -1 || empresa.id.toString().indexOf(query) > -1 || empresa.id_sistema.toString().indexOf(query) > -1;
                });
                return {
                    results: filteredData.map(function(empresa) {
                        return {
                            id: empresa.id,
                            text: '<strong>' + empresa.nome + '</strong>'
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
        placeholder: 'Selecione um colaborador',
        allowClear: true
    });
    $('#id_sistema').select2({
        placeholder: 'Selecione um sistema',
        allowClear: true
    });
    $('#id_dia_vencimento').select2({
        placeholder: 'Selecione uma data',
        allowClear: true
    });
    $('#id_estado_civil').select2({
        placeholder: 'Selecione uma opção',
        allowClear: true
    });
    // Funções referentes aos formulários de cadastro e edição
    $(confirmBtn).on('click', function() {
       form.submit();});
    $('#staticBackdrop').on('keydown', function(e) {
      var keyCode = e.which || e.keyCode;
      if (keyCode === 83 || keyCode === 78) {
        if (keyCode === 83) { // 's'
          confirmBtn.click();
        } else if (keyCode === 78) { // 'n'
          btnRecusa.click();
        }
      }});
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
    $(idSistema).on('keydown', function(e) {
       if (e.key === 'Enter') {
          e.preventDefault();
       }});
    $(admin).on('keydown', function(e) {
       if (e.key === 'Enter') {
          e.preventDefault();
       }});
    $(nomeField).on('keydown', function(e) {
       if (e.key === 'Enter') {
          e.preventDefault();
       }});
    $(dataAniversarioField).on('keydown', function(e) {
       if (e.key === 'Enter') {
          e.preventDefault();
       }});
    $(nomeComputadorField).on('keydown', function(e) {
       if (e.key === 'Enter') {
          e.preventDefault();
       }});
    $(numeroAnyDeskField).on('keydown', function(e) {
       if (e.key === 'Enter') {
          e.preventDefault();
       }});
    $(idProtocolo).on('keydown', function(e) {
       if (e.key === 'Enter') {
          e.preventDefault();
       }});
    $(idSerial).on('keydown', function(e) {
       if (e.key === 'Enter') {
          e.preventDefault();
       }});
    $(idDataEmissao).on('keydown', function(e) {
       if (e.key === 'Enter') {
          e.preventDefault();
       }});
    $(idDataEntrega).on('keydown', function(e) {
       if (e.key === 'Enter') {
          e.preventDefault();
       }});
    $(idTelefone).on('keydown', function(e) {
       if (e.key === 'Enter') {
          e.preventDefault();
       }});
    $(idDescricao).on('keydown', function(e) {
       if (e.key === 'Enter') {
          e.preventDefault();
       }});
    $(idDefeito).on('keydown', function(e) {
       if (e.key === 'Enter') {
          e.preventDefault();
       }});
    $(idSolucao).on('keydown', function(e) {
       if (e.key === 'Enter') {
          e.preventDefault();
       }});
    $(idItens).on('keydown', function(e) {
       if (e.key === 'Enter') {
          e.preventDefault();
       }});
    // Animação alert e progress bar
    var $alert = $('.alert');
    var $progressBar = $('.progress-bar');
    var tempoExibicao = 5000;
    var diminuirProgresso = function () {
        var inicio = new Date().getTime();
        var intervalo = 100; // Intervalo de atualização da barra de progresso (100ms).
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
    // Define a data atual no campo de entrada de data
    function obterDataAtual() {
        const dataAtual = new Date();
        const ano = dataAtual.getFullYear();
        let mes = (dataAtual.getMonth() + 1).toString().padStart(2, '0'); // Adiciona zero à esquerda, se necessário
        let dia = dataAtual.getDate().toString().padStart(2, '0'); // Adiciona zero à esquerda, se necessário
        return `${dia}-${mes}-${ano}`;}
    if ($('#data_inicio, #data_fim').val() === "") {
        $('#data_inicio, #data_fim').val(obterDataAtual());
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
    if ($('#data, #id_data_aniversario, #id_data_emissao, #data_inicio1, #data_fim1, #id_data_doc, #id_data_prop').val() === "") {
        $('#data, #id_data_aniversario, #id_data_emissao, #data_inicio1, #data_fim1, #id_data_doc, #id_data_prop').val(obterDataAtual2());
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
    const telefoneFormatado = (event) => {
        let input = event.target;
        input.value = phoneMask(input.value);
    };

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
        value = value.replace(/\D/g, ''); // Remove todos os caracteres não numéricos

        if (value.length <= 10) {
            value = value.replace(/(\d{2})(\d{4})(\d{4})/, '($1) $2-$3'); // Formata números com 10 dígitos
        } else {
            value = value.replace(/(\d{2})(\d{5})(\d{4})/, '($1) $2-$3'); // Formata números com 11 dígitos
        }

        return value;
    };

    // Adiciona o manipulador de eventos ao campo de telefone
    $('#id_telefone, #id_fone, #id_contato_administrador').on('input', function(event) {
        telefoneFormatado(event);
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
    $('#id_cep_administrador').on('input', function(event) {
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

    $('#data, #id_data_aniversario, #id_data_prop, #id_data_certificado, #id_data_nascimento, #id_data_nascimento_administrador, #data_inicio1, #data_fim1, #id_data_emissao, #id_data_entrega').on('input', function(event) {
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
    let selectors = '#id_valor_instalacao, #id_valor_assessoria, #id_vl_imp, #id_dsct_imp, #id_vl_fin_imp, #id_vl_ass, #id_dsct_ass, #id_vl_fin_ass';

    // Inicializa todos os inputs com "0,00"
    $(selectors).each(function() {
        if (!$(this).val()) {
            $(this).val("0,00");
        }
    });

    // Função para formatar a entrada de moeda
    function formatCurrency(input) {
        let value = input.value.replace(/\D/g, ''); // Remove todos os caracteres não numéricos
        let formattedValue = (parseFloat(value) / 100).toFixed(2) // Converte para float e formata com 2 casas decimais
                            .replace('.', ',') // Substitui ponto por vírgula
                            .replace(/\B(?=(\d{3})+(?!\d))/g, '.'); // Adiciona pontos como separadores de milhar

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
      const dataFormatada = formatarDataParaBackend(dataInput);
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