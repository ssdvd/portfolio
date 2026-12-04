# Portfólio

Meu portfólio pessoal, com foco em Cloud, DevOps e SRE: experiência, formação, skills, certificações e projetos.

🌐 **No ar em [portfolio.ssdvdlab.tech](https://portfolio.ssdvdlab.tech/)**

## Sobre o site

- Página única e estática, em HTML, CSS e JavaScript puros, sem frameworks nem etapa de build.
- Tema claro e escuro, seguindo a preferência do sistema e lembrando a escolha no `localStorage`.
- Filtro de projetos por categoria.
- Publicado no Coolify (app `portfolio`) a partir da branch `main`.

## Rodando localmente

Basta abrir o `index.html` no navegador ou, se preferir, servir a pasta:

```bash
python3 -m http.server 8000
```

Acesse <http://localhost:8000>.

## Estrutura

```
index.html   # conteúdo da página
style.css    # estilos e temas
script.js    # alternância de tema e filtro de projetos
assets/      # avatar, favicon e badges das certificações
```

## Publicação

Depois do merge na `main`, implante o app `portfolio` no Coolify (botão Deploy ou `POST /api/v1/deploy?uuid=mdpfxgkaejmhprwkoalkta8m`).

### Cabeçalhos de segurança

O site é montado pelo buildpack do Coolify, sem nginx próprio. Os cabeçalhos (HSTS, CSP, `X-Frame-Options`, Permissions-Policy) ficam no Traefik da VPS, em `/data/coolify/proxy/dynamic/portfolio-headers.yaml`; a cópia está no repo privado `ssdvd/vps-ssdvdlab`. O router de lá aponta para o serviço `https-0-mdpfxgkaejmhprwkoalkta8m@docker`: se o app for recriado, o UUID muda e o arquivo precisa ser ajustado.

A CSP libera os `<script>` inline do tema pelo hash. **Se mudar um script inline**, recalcule os hashes a partir do HTML servido (não da cópia local: o CRLF muda o hash) e troque no arquivo:

```bash
curl -s https://portfolio.ssdvdlab.tech/ | python3 -c "import sys,re,hashlib,base64;[print(base64.b64encode(hashlib.sha256(s.encode()).digest()).decode()) for s in re.findall(r'<script>(.*?)</script>',sys.stdin.read(),re.S)]"
```

Depois, abra o site e confira o console do navegador: não pode haver violação de CSP. Script externo (`.js`) não precisa de hash.

## Contato

[LinkedIn](https://www.linkedin.com/in/-dss/) · [Credly](https://www.credly.com/users/dss) · [Medium](https://medium.com/@ssdvd) · [GitHub](https://github.com/ssdvd)
