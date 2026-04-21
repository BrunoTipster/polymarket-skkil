# 🚀 GUIA DE DEPLOY PARA GITHUB

## 📋 PREPARAÇÃO ANTES DO COMMIT

### 1️⃣ VERIFICAR ARQUIVOS SENSÍVEIS

**NUNCA commitar:**
- `.env` (credenciais reais)
- `.poly_creds.json` (credenciais L2)
- `logs/` (dados pessoais)
- `__pycache__/` (arquivos temporários)
- `.vscode/` (configurações locais)

### 2️⃣ CRIAR .gitignore

```bash
# Criar arquivo .gitignore na raiz do projeto
cat > .gitignore << 'EOF'
# Credenciais
.env
.poly_creds.json
*.key
*.pem

# Logs
logs/
*.log

# Python
__pycache__/
*.py[cod]
*$py.class
*.so
.Python
build/
develop-eggs/
dist/
downloads/
eggs/
.eggs/
lib/
lib64/
parts/
sdist/
var/
wheels/
*.egg-info/
.installed.cfg
*.egg

# Virtual Environment
venv/
ENV/
env/

# IDE
.vscode/
.idea/
*.swp
*.swo
*~

# OS
.DS_Store
Thumbs.db

# Dados sensíveis
chaves/
*.csv
daily_state.json
EOF
```

---

## 🔧 COMANDOS GIT

### INICIALIZAR REPOSITÓRIO

```bash
# Na pasta do projeto
cd skill_ia

# Inicializar git
git init

# Adicionar .gitignore
git add .gitignore

# Primeiro commit
git add .
git commit -m "🎉 Initial commit: Bot Polymarket automatizado"
```

### CRIAR REPOSITÓRIO NO GITHUB

**Opção 1: Via Web**
1. Acesse https://github.com/new
2. Nome: `polymarket-bot-skill-ia`
3. Descrição: `Bot automatizado de trading na Polymarket com detecção de edge em mercados de clima`
4. Visibilidade: **Private** (recomendado)
5. NÃO inicializar com README (já temos)
6. Criar repositório

**Opção 2: Via GitHub CLI**
```bash
# Instalar GitHub CLI (se não tiver)
# Windows: winget install GitHub.cli
# Mac: brew install gh
# Linux: apt install gh

# Login
gh auth login

# Criar repositório privado
gh repo create polymarket-bot-skill-ia --private --source=. --remote=origin
```

### CONECTAR E ENVIAR

```bash
# Adicionar remote
git remote add origin https://github.com/SEU_USUARIO/polymarket-bot-skill-ia.git

# Verificar remote
git remote -v

# Enviar para GitHub
git branch -M main
git push -u origin main
```

---

## 📝 README.md PARA GITHUB

Certifique-se que o README.md contém:

```markdown
# 🤖 Polymarket Bot - Skill IA

Bot automatizado de trading na Polymarket focado em mercados de clima.

## ⚠️ AVISO IMPORTANTE

Este bot opera com dinheiro real. Use por sua conta e risco.
Trading envolve risco de perda de capital.

## 🚀 Quick Start

\`\`\`bash
# 1. Clone o repositório
git clone https://github.com/SEU_USUARIO/polymarket-bot-skill-ia.git
cd polymarket-bot-skill-ia

# 2. Instale dependências
pip install -r requirements_minimal.txt

# 3. Configure
cp .env.example .env
# Edite .env com suas credenciais

# 4. Teste
python bot_main.py --paper
\`\`\`

## 📚 Documentação

- [README.md](README.md) - Documentação completa
- [GUIA_AUTOMACAO_BOT.md](GUIA_AUTOMACAO_BOT.md) - Template para novos bots
- [DEPLOY_GITHUB.md](DEPLOY_GITHUB.md) - Este arquivo

## 📄 Licença

Uso pessoal. Não redistribuir sem permissão.
```

---

## 🔒 SEGURANÇA

### VERIFICAR ANTES DE PUSH

```bash
# Verificar o que será commitado
git status

# Ver diferenças
git diff

# Verificar se .env está ignorado
git check-ignore .env
# Deve retornar: .env

# Verificar se logs estão ignorados
git check-ignore logs/
# Deve retornar: logs/

# Listar arquivos que serão commitados
git ls-files
# NÃO deve aparecer: .env, .poly_creds.json, logs/
```

### SE COMMITOU CREDENCIAIS POR ENGANO

```bash
# REMOVER arquivo do histórico
git filter-branch --force --index-filter \
  "git rm --cached --ignore-unmatch .env" \
  --prune-empty --tag-name-filter cat -- --all

# Forçar push (CUIDADO!)
git push origin --force --all

# MELHOR: Deletar repositório e recriar
# 1. Deletar no GitHub
# 2. Trocar todas as credenciais
# 3. Recriar repositório limpo
```

---

## 📦 ESTRUTURA FINAL NO GITHUB

```
polymarket-bot-skill-ia/
├── .gitignore                      ✅ Commitado
├── README.md                       ✅ Commitado
├── GUIA_AUTOMACAO_BOT.md          ✅ Commitado
├── DEPLOY_GITHUB.md               ✅ Commitado
├── .env.example                   ✅ Commitado
├── requirements_minimal.txt       ✅ Commitado
├── config_bot.py                  ✅ Commitado
├── authenticator.py               ✅ Commitado
├── weather_api.py                 ✅ Commitado
├── market_detector.py             ✅ Commitado
├── edge_calculator.py             ✅ Commitado
├── order_executor.py              ✅ Commitado
├── risk_control.py                ✅ Commitado
├── telegram_alerts.py             ✅ Commitado
├── bot_main.py                    ✅ Commitado
├── .env                           ❌ IGNORADO
├── .poly_creds.json               ❌ IGNORADO
└── logs/                          ❌ IGNORADO
```

---

## 🔄 WORKFLOW DE ATUALIZAÇÕES

### FAZER MUDANÇAS

```bash
# 1. Criar branch para feature
git checkout -b feature/nova-funcionalidade

# 2. Fazer mudanças
# ... editar arquivos ...

# 3. Testar
python bot_main.py --paper

# 4. Commit
git add .
git commit -m "✨ Adiciona suporte a mercados Celsius"

# 5. Push
git push origin feature/nova-funcionalidade

# 6. Criar Pull Request no GitHub
# 7. Merge após revisão
# 8. Voltar para main
git checkout main
git pull origin main
```

### SINCRONIZAR COM REMOTO

```bash
# Baixar atualizações
git pull origin main

# Resolver conflitos (se houver)
# ... editar arquivos conflitantes ...
git add .
git commit -m "🔀 Merge: resolve conflitos"

# Enviar
git push origin main
```

---

## 📊 RELEASES

### CRIAR RELEASE

```bash
# Tag de versão
git tag -a v1.0.0 -m "🎉 Release v1.0.0: Bot funcional com suporte Celsius"

# Enviar tag
git push origin v1.0.0

# Criar release no GitHub
gh release create v1.0.0 \
  --title "v1.0.0 - Bot Funcional" \
  --notes "
## ✨ Novidades
- Suporte a mercados Celsius
- Detecção automática de eventos negRisk
- Take Profit e Stop Loss automáticos

## 🐛 Correções
- Fix: coordenadas Seoul corrigidas
- Fix: cálculo de probabilidade Celsius

## 📝 Documentação
- Guia completo de automação
- Template para novos bots
"
```

---

## 🌐 DEPLOY EM SERVIDOR

### VIA GIT CLONE

```bash
# No servidor (VPS/Cloud)
ssh usuario@seu-servidor.com

# Instalar dependências
sudo apt update
sudo apt install python3 python3-pip git

# Clone
git clone https://github.com/SEU_USUARIO/polymarket-bot-skill-ia.git
cd polymarket-bot-skill-ia

# Configurar
cp .env.example .env
nano .env  # Editar credenciais

# Instalar
pip3 install -r requirements_minimal.txt

# Testar
python3 bot_main.py --test-auth

# Rodar em background
nohup python3 bot_main.py --paper > bot.out 2>&1 &

# Ou usar PM2
npm install -g pm2
pm2 start bot_main.py --interpreter python3 --name polymarket-bot -- --paper
pm2 save
pm2 startup
```

---

## 🔐 SECRETS DO GITHUB

### CONFIGURAR SECRETS (para CI/CD)

1. Acesse: `Settings` → `Secrets and variables` → `Actions`
2. Adicione secrets:
   - `PRIVATE_KEY`
   - `TELEGRAM_TOKEN`
   - `TELEGRAM_CHAT_ID`

### USAR EM GITHUB ACTIONS

```yaml
# .github/workflows/test.yml
name: Test Bot

on: [push, pull_request]

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      
      - name: Set up Python
        uses: actions/setup-python@v4
        with:
          python-version: '3.10'
      
      - name: Install dependencies
        run: |
          pip install -r requirements_minimal.txt
      
      - name: Test authentication
        env:
          PRIVATE_KEY: ${{ secrets.PRIVATE_KEY }}
          PAPER_TRADING: true
        run: |
          python bot_main.py --test-auth
```

---

## 📱 MONITORAMENTO

### CONFIGURAR WEBHOOKS

```python
# webhook_server.py
from flask import Flask, request
import subprocess

app = Flask(__name__)

@app.route('/webhook', methods=['POST'])
def webhook():
    if request.method == 'POST':
        # Atualizar código
        subprocess.run(['git', 'pull', 'origin', 'main'])
        # Reiniciar bot
        subprocess.run(['pm2', 'restart', 'polymarket-bot'])
        return 'OK', 200

if __name__ == '__main__':
    app.run(port=5000)
```

### CONFIGURAR NO GITHUB

1. `Settings` → `Webhooks` → `Add webhook`
2. Payload URL: `http://seu-servidor.com:5000/webhook`
3. Content type: `application/json`
4. Events: `Just the push event`

---

## 🎯 CHECKLIST FINAL

### ANTES DO PRIMEIRO PUSH
- [ ] .gitignore criado e testado
- [ ] .env removido do tracking
- [ ] Logs removidos do tracking
- [ ] README.md completo
- [ ] Código testado localmente
- [ ] Credenciais fake no .env.example

### APÓS PUSH
- [ ] Verificar arquivos no GitHub
- [ ] Confirmar que .env NÃO está lá
- [ ] Confirmar que logs/ NÃO estão lá
- [ ] README renderizando corretamente
- [ ] Repositório privado (se necessário)

### DEPLOY EM SERVIDOR
- [ ] Git clone funcionando
- [ ] Dependências instaladas
- [ ] .env configurado
- [ ] Bot testado em paper
- [ ] Logs sendo gerados
- [ ] Telegram funcionando
- [ ] Monitoramento ativo

---

## 🆘 TROUBLESHOOTING

### "Permission denied (publickey)"
```bash
# Gerar chave SSH
ssh-keygen -t ed25519 -C "seu-email@example.com"

# Adicionar ao ssh-agent
eval "$(ssh-agent -s)"
ssh-add ~/.ssh/id_ed25519

# Adicionar ao GitHub
cat ~/.ssh/id_ed25519.pub
# Copiar e colar em: Settings → SSH and GPG keys → New SSH key

# Usar SSH remote
git remote set-url origin git@github.com:SEU_USUARIO/polymarket-bot-skill-ia.git
```

### "Large files detected"
```bash
# GitHub tem limite de 100MB por arquivo
# Remover arquivo grande
git rm --cached arquivo_grande.csv

# Adicionar ao .gitignore
echo "arquivo_grande.csv" >> .gitignore

# Commit
git add .gitignore
git commit -m "Remove arquivo grande"
```

### "Merge conflict"
```bash
# Ver conflitos
git status

# Editar arquivos conflitantes
# Procurar por: <<<<<<< HEAD

# Após resolver
git add .
git commit -m "Resolve conflitos"
git push
```

---

## 📚 RECURSOS

### DOCUMENTAÇÃO
- [GitHub Docs](https://docs.github.com)
- [Git Book](https://git-scm.com/book/en/v2)
- [GitHub Actions](https://docs.github.com/en/actions)

### FERRAMENTAS
- [GitHub Desktop](https://desktop.github.com/) - GUI para Git
- [GitKraken](https://www.gitkraken.com/) - Cliente Git visual
- [GitHub CLI](https://cli.github.com/) - CLI oficial

---

## ✅ COMANDOS RÁPIDOS

```bash
# Status
git status

# Adicionar tudo
git add .

# Commit
git commit -m "mensagem"

# Push
git push

# Pull
git pull

# Ver histórico
git log --oneline

# Ver branches
git branch -a

# Criar branch
git checkout -b nome-branch

# Trocar branch
git checkout main

# Merge
git merge nome-branch

# Tag
git tag v1.0.0

# Push tag
git push origin v1.0.0
```

---

**PRONTO PARA DEPLOY! 🚀**

*Última atualização: Abril 2026*
