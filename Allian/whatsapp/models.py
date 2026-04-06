from django.db import models

class WhatsAppContato(models.Model):
    numero = models.CharField(max_length=20, unique=True)
    nome = models.CharField(max_length=120, blank=True, null=True)
    foto_url = models.URLField(blank=True, null=True)
    ultimo_acesso = models.DateTimeField(blank=True, null=True)
    ultimo_read_em = models.DateTimeField(blank=True, null=True)
    criado_em = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.numero

class WhatsAppMensagem(models.Model):
    TIPO_CHOICES = [
        ('text', 'Texto'),
        ('image', 'Imagem'),
        ('document', 'Documento'),
        ('video', 'Vídeo'),
        ('audio', 'Áudio'),
    ]
    contato = models.ForeignKey(WhatsAppContato, on_delete=models.CASCADE)
    direcao = models.CharField(max_length=10)  # enviado / recebido
    tipo = models.CharField(max_length=20, choices=TIPO_CHOICES)
    texto = models.TextField(blank=True, null=True)
    wamid = models.CharField(max_length=255, unique=True, blank=True, null=True)
    STATUS_CHOICES = [
        ('pending', 'Pendente'),
        ('sent', 'Enviada'),
        ('delivered', 'Entregue'),
        ('read', 'Lida'),
        ('failed', 'Falhou'),
    ]
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    lido = models.BooleanField(default=False)
    arquivo = models.FileField(upload_to='whatsapp/', blank=True, null=True)
    media_id = models.CharField(max_length=255, blank=True, null=True)
    criado_em = models.DateTimeField(auto_now_add=True)
    atualizado_em = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.contato.numero} - {self.tipo}"
    class Meta:
        ordering = ['criado_em']
        indexes = [
            models.Index(fields=['contato', 'criado_em']),
            models.Index(fields=['contato', 'atualizado_em']),  # 👈 adiciona
        ]