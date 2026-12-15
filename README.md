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

Deploy automático: o push na `main` roda o workflow [.github/workflows/ci.yml](.github/workflows/ci.yml), que entra na tailnet e faz o deploy do app `portfolio` no Coolify. Para refazer sem push: Actions → CI/CD → Run workflow.

### Cabeçalhos de segurança

O site é montado pelo buildpack do Coolify, sem nginx próprio. Os cabeçalhos (HSTS, CSP, `X-Frame-Options`, Permissions-Policy) ficam no Traefik da VPS, em `/data/coolify/proxy/dynamic/portfolio-headers.yaml`; a cópia está no repo privado `ssdvd/vps-ssdvdlab`. O router de lá aponta para o serviço `https-0-mdpfxgkaejmhprwkoalkta8m@docker`: se o app for recriado, o UUID muda e o arquivo precisa ser ajustado.

A CSP não libera script inline. Todo JavaScript fica em arquivo: `script.js` (interações) e `tema.js` (aplica o tema salvo; é carregado no `<head>` sem `defer` para não piscar o tema errado). **Não coloque `<script>` inline, `onclick=` nem `style=` no HTML**: o navegador bloqueia. Se precisar mesmo, a CSP terá que ganhar o hash do trecho, em `portfolio-headers.yaml`.

Depois de publicar, abra o site e confira o console do navegador: não pode haver violação de CSP.

## Contato

[LinkedIn](https://www.linkedin.com/in/-dss/) · [Credly](https://www.credly.com/users/dss) · [Medium](https://medium.com/@ssdvd) · [GitHub](https://github.com/ssdvd)
