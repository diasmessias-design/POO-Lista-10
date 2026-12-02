import streamlit as st
from service import Service

class IndexUI:

    @staticmethod
    def main():
        st.sidebar.title("Comércio Eletrônico")

        if "usuario" not in st.session_state:
            st.session_state["usuario"] = None

        if "carrinho" not in st.session_state:
            st.session_state["carrinho"] = {}

        usuario = st.session_state["usuario"]

        if usuario is None:
            IndexUI.menu_visitante()

        elif usuario.email == "admin":
            IndexUI.menu_admin()

        else:
            IndexUI.menu_cliente()

    @staticmethod
    def menu_visitante():
        opcao = st.sidebar.selectbox(
            "Selecione uma opção",
            ["Entrar no sistema", "Abrir conta"]
        )

        if opcao == "Entrar no sistema":
            LoginUI.main()

        elif opcao == "Abrir conta":
            AbrirContaUI.main()

    @staticmethod
    def menu_admin():
        usuario = st.session_state["usuario"]

        st.sidebar.write(f"Olá, {usuario.nome}!")
        st.sidebar.caption("Perfil: Administrador")

        opcao = st.sidebar.selectbox(
            "Selecione uma opção",
            [
                "Início",
                "Clientes",
                "Categorias",
                "Produtos",
                "Reajustar Preços",
                "Listar Vendas"
            ]
        )

        if st.sidebar.button("Sair do sistema"):
            IndexUI.logout()

        if opcao == "Início":
            st.title("Sistema de Comércio Eletrônico")
            st.write("Bem-vindo ao painel administrativo!")

        elif opcao == "Clientes":
            ManterClienteUI.main()

        elif opcao == "Categorias":
            ManterCategoriaUI.main()

        elif opcao == "Produtos":
            ManterProdutoUI.main()

        elif opcao == "Reajustar Preços":
            ReajustarProdutoUI.main()

        elif opcao == "Listar Vendas":
            ListarVendasUI.main()

    @staticmethod
    def menu_cliente():
        usuario = st.session_state["usuario"]

        st.sidebar.write(f"Olá, {usuario.nome}!")
        st.sidebar.caption("Perfil: Cliente")

        opcao = st.sidebar.selectbox(
            "Selecione uma opção",
            [
                "Início",
                "Listar Produtos",
                "Inserir no Carrinho",
                "Visualizar Carrinho",
                "Comprar Carrinho",
                "Minhas Compras"
            ]
        )

        if st.sidebar.button("Sair do sistema"):
            IndexUI.logout()

        if opcao == "Início":
            st.title("Sistema de Comércio Eletrônico")
            st.write(f"Bem-vindo, {usuario.nome}!")

        elif opcao == "Listar Produtos":
            ListarProdutosUI.main()

        elif opcao == "Inserir no Carrinho":
            InserirCarrinhoUI.main()

        elif opcao == "Visualizar Carrinho":
            VisualizarCarrinhoUI.main()

        elif opcao == "Comprar Carrinho":
            ComprarCarrinhoUI.main()

        elif opcao == "Minhas Compras":
            MinhasComprasUI.main()


    @staticmethod
    def logout():
        st.session_state.clear()
        st.rerun()

class LoginUI:

    @staticmethod
    def main():
        st.title("Entrar no sistema")

        with st.form("form_login"):
            email = st.text_input("E-mail")
            senha = st.text_input("Senha", type="password")

            confirmar = st.form_submit_button("Entrar")

        if confirmar:
            if not email.strip() or not senha:
                st.error("Preencha todos os campos!")
                return

            cliente = Service.cliente_autenticar(
                email, senha
            )

            if cliente is not None:
                st.session_state["usuario"] = cliente
                st.rerun()

            else:
                st.error("E-mail ou senha incorretos!")

class AbrirContaUI:

    @staticmethod
    def main():
        st.title("Abrir conta")

        with st.form("form_abrir_conta"):
            nome = st.text_input("Nome")
            email = st.text_input("E-mail")
            fone = st.text_input("Telefone")

            senha = st.text_input(
                "Senha", type="password"
            )

            confirmar_senha = st.text_input(
                "Confirme a senha", type="password"
            )

            confirmar = st.form_submit_button(
                "Cadastrar"
            )

        if confirmar:
            if senha != confirmar_senha:
                st.error("As senhas não coincidem!")
                return

            try:
                Service.cliente_abrir_conta(
                    nome, email, fone, senha
                )

                st.success("Conta criada com sucesso!")
                st.info("Selecione Entrar no sistema no menu lateral.")

            except ValueError as erro:
                st.error(str(erro))

class ManterClienteUI:

    @staticmethod
    def main():
        st.title("Cadastro de Clientes")

        opcao = st.selectbox(
            "Selecione uma operação",
            ["Listar", "Inserir", "Atualizar", "Excluir"]
        )

        if opcao == "Listar":
            ManterClienteUI.listar()
        elif opcao == "Inserir":
            ManterClienteUI.inserir()
        elif opcao == "Atualizar":
            ManterClienteUI.atualizar()
        elif opcao == "Excluir":
            ManterClienteUI.excluir()

    @staticmethod
    def listar():
        st.subheader("Lista de Clientes")

        clientes = Service.cliente_listar()

        if len(clientes) == 0:
            st.info("Nenhum cliente cadastrado.")
        else:
            dados = []

            for cliente in clientes:
                dados.append({
                    "ID": cliente.id,
                    "Nome": cliente.nome,
                    "E-mail": cliente.email,
                    "Telefone": cliente.fone
                })
            st.dataframe(dados, use_container_width=True)

    @staticmethod
    def inserir():
        st.subheader("Inserir Cliente")

        with st.form("form_inserir_cliente"):
            nome = st.text_input("Nome")
            email = st.text_input("E-mail")
            fone = st.text_input("Telefone")

            senha = st.text_input(
                "Senha", type="password"
            )

            confirmar_senha = st.text_input(
                "Confirme a senha", type="password"
            )

            confirmar = st.form_submit_button("Inserir")

        if confirmar:
            if senha != confirmar_senha:
                st.error("As senhas não coincidem!")
                return

            try:
                Service.cliente_abrir_conta(
                    nome, email, fone, senha
                )

                st.success("Cliente inserido com sucesso!")

            except ValueError as erro:
                st.error(str(erro))

    @staticmethod
    def atualizar():
        st.subheader("Atualizar Cliente")

        clientes = Service.cliente_listar()

        if len(clientes) == 0:
            st.info("Nenhum cliente cadastrado.")
            return
        cliente = st.selectbox(
            "Selecione o cliente",
            clientes,
            format_func=lambda c: f"{c.id} - {c.nome}"
        )
        with st.form("form_atualizar_cliente"):
            nome = st.text_input("Nome", value=cliente.nome)
            email = st.text_input("E-mail", value=cliente.email)
            fone = st.text_input("Telefone", value=cliente.fone)

            confirmar = st.form_submit_button("Atualizar")

        if confirmar:
            if nome.strip() and email.strip() and fone.strip():
                try:
                    Service.cliente_atualizar(
                        cliente.id,
                        nome.strip(),
                        email.strip(),
                        fone.strip()
                    )

                    st.success(
                        "Cliente atualizado com sucesso!"
                    )

                except ValueError as erro:
                    st.error(str(erro))

            else:
                st.error("Preencha todos os campos.")

    @staticmethod
    def excluir():
        st.subheader("Excluir Cliente")

        clientes = [
            c for c in Service.cliente_listar()
            if c.email.strip().lower() != "admin"
        ]

        if not clientes:
            st.info("Nenhum cliente disponível para exclusão.")
            return

        cliente = st.selectbox(
            "Selecione o cliente para excluir",
            clientes,
            format_func=lambda c: f"{c.id} - {c.nome}"
        )

        st.warning(
            f"Você está prestes a excluir o cliente: "
            f"{cliente.nome}"
        )

        if st.button("Confirmar Exclusão"):
            try:
                Service.cliente_excluir(cliente.id)
                st.success("Cliente excluído com sucesso!")

            except ValueError as erro:
                st.error(str(erro))
         

class ManterCategoriaUI:

    @staticmethod
    def main():
        st.title("Cadastro de Categorias")

        opcao = st.selectbox(
            "Selecione uma operação",
            ["Listar", "Inserir", "Atualizar", "Excluir"]
        )

        if opcao == "Listar":
            ManterCategoriaUI.listar()
        elif opcao == "Inserir":
            ManterCategoriaUI.inserir()
        elif opcao == "Atualizar":
            ManterCategoriaUI.atualizar()
        elif opcao == "Excluir":
            ManterCategoriaUI.excluir()

    @staticmethod
    def listar():
        st.subheader("Lista de Categorias")

        categorias = Service.categoria_listar()

        if len(categorias) == 0:
            st.info("Nenhuma categoria cadastrada")
        else:
            dados = []

            for categoria in categorias:
                dados.append({
                    "ID": categoria.id,
                    "Descrição": categoria.descricao
                })
            st.dataframe(dados, use_container_width=True)

    @staticmethod
    def inserir():
        st.subheader("Inserir Categoria")

        with st.form("form_inserir_categoria"):
            descricao = st.text_input("Descrição")
            confirmar = st.form_submit_button("Inserir")

        if confirmar:
            if descricao.strip():
                Service.categoria_inserir(descricao.strip())
                st.success("Categoria inserida com sucesso!")
            else:
                st.error("Informe a descrição da categoria")

    @staticmethod
    def atualizar():
        st.subheader("Atualizar Categoria")

        categorias = Service.categoria_listar()

        if len(categorias) == 0:
            st.info("Nenhuma categoria cadastrada.")
            return
        categoria = st.selectbox(
            "Selecione a categoria",
            categorias,
            format_func=lambda c: f"{c.id} - {c.descricao}"
        )
        with st.form("form_atualizar_categoria"):
            descricao = st.text_input(
                "Descrição",
                value=categoria.descricao
            )
            confirmar = st.form_submit_button("Atualizar")

        if confirmar:
            if descricao.strip():
                Service.categoria_atualizar(
                    categoria.id,
                    descricao.strip()
                )
                st.success("Categoria atualizada com sucesso!")
            else:
                st.error("Informe a descrição da categoria.")

    @staticmethod
    def excluir():
        st.subheader("Excluir Categoria")

        categorias = Service.categoria_listar()

        if len(categorias) == 0:
            st.info("Nenhuma categoria cadastrada")
            return

        categoria = st.selectbox(
            "Selecione a categoria para excluir",
            categorias,
            format_func=lambda c: f"{c.id} - {c.descricao}"
        )

        st.warning(
            f"Você está prestes a excluir a categoria: "
            f"{categoria.descricao}"
        )
        if st.button("Confirmar Exclusão"):
            Service.categoria_excluir(categoria.id)
            st.success("Categoria excluída com sucesso!")

class ManterProdutoUI:

    @staticmethod
    def main():
        st.title("Cadastro de Produtos")

        opcao = st.selectbox(
            "Selecione uma operação",
            ["Listar", "Inserir", "Atualizar", "Excluir"]
        )
        if opcao == "Listar":
            ManterProdutoUI.listar()
        elif opcao == "Inserir":
            ManterProdutoUI.inserir()
        elif opcao == "Atualizar":
            ManterProdutoUI.atualizar()
        elif opcao == "Excluir":
            ManterProdutoUI.excluir()

    @staticmethod
    def listar():
        st.subheader("Lista de Produtos")

        produtos = Service.produto_listar()
        categorias = Service.categoria_listar()

        if len(produtos) == 0:
            st.info("Nenhum produto cadastrado")
        else:
            dados = []
            for produto in produtos:
                nome_categoria = "Sem categoria"

                for categoria in categorias:
                    if categoria.id == produto.idCategoria:
                        nome_categoria = categoria.descricao
                        break

                dados.append({
                    "ID": produto.id,
                    "Descrição": produto.descricao,
                    "Preço": produto.preco,
                    "Estoque": produto.estoque,
                    "Categoria": nome_categoria
                })
            st.dataframe(dados, use_container_width=True)

    @staticmethod
    def inserir():
        st.subheader("Inserir Produto")

        categorias = Service.categoria_listar()

        if len(categorias) == 0:
            st.warning("Cadastre uma categoria primeiro.")
            return

        with st.form("form_inserir_produto"):
            descricao = st.text_input("Descrição")
            preco = st.number_input(
                "Preço", min_value=0.0,
                step=0.01,
                format="%.2f"
            )

            estoque = st.number_input(
                "Estoque",
                min_value=0,
                step=1
            )
            categoria = st.selectbox(
                "Categoria", 
                categorias,
                format_func=lambda c: c.descricao
            )
            confirmar = st.form_submit_button("Inserir")

        if confirmar:
            if descricao.strip():
                Service.produto_inserir(
                    descricao.strip(),
                    preco,
                    estoque,
                    categoria.id
                )
                st.success("Produto inserido com sucesso")
            else:
                st.error("Informe a descrição do produto")

    @staticmethod
    def atualizar():
        st.subheader("Atualizar Produto")

        produtos = Service.produto_listar()
        categorias = Service.categoria_listar()

        if len(produtos) == 0:
            st.info("Nenhum produto cadastrado")
            return
        if len(categorias) == 0:
            st.warning("Nenhuma categoria cadastrada")
            return

        produto = st.selectbox(
            "Selecione o produto",
            produtos,
            format_func=lambda p: f"{p.id} - {p.descricao} "
        )
        indice = 0

        for i, categoria in enumerate(categorias):
            if categoria.id == produto.idCategoria:
                indice = i
                break
        with st.form(f"form_atualizar_produto_{produto.id}"):
            descricao = st.text_input(
                "Descrição",
                value=produto.descricao
            )

            preco = st.number_input(
                "Preço",
                min_value=0.0,
                value=float(produto.preco),
                step=0.01,
                format="%.2f"
            )
            estoque = st.number_input(
                "Estoque",
                min_value=0,
                value=produto.estoque,
                step=1
            )
            categoria = st.selectbox(
                "Categoria",
                categorias,
                index=indice,
                format_func=lambda c: c.descricao
            )

            confirmar = st.form_submit_button("Atualizar")

        if confirmar:
            if descricao.strip():
                Service.produto_atualizar(
                    produto.id,
                    descricao.strip(),
                    preco,
                    estoque,
                    categoria.id
                )
                st.success("Produto atualizado com sucesso!")
            else:
                st.error("Informe a descrição do produto.")

    @staticmethod
    def excluir():
        st.subheader("Excluir Produto")

        produtos = Service.produto_listar()

        if len(produtos) == 0:
            st.info("Nenhum produto cadastrado.")
            return

        produto = st.selectbox(
            "Selecione o produto para excluir",
            produtos,
            format_func=lambda p: f"{p.id} - {p.descricao}"
        )

        st.warning(
            f"Você está prestes a excluir o produto: "
            f"{produto.descricao}"
        )

        if st.button("Confirmar Exclusão"):
            Service.produto_excluir(produto.id)
            st.success("Produto excluído com sucesso!")
    
    
class ReajustarProdutoUI:

    @staticmethod
    def main():
        st.title("Reajuste de Preços")
        ReajustarProdutoUI.reajustar()

    @staticmethod
    def reajustar():
        st.subheader("Reajustar Preços dos Produtos")

        produtos = Service.produto_listar()

        if len(produtos) == 0:
            st.info("Nenhum produto cadastrado.")
            return

        with st.form("form_reajustar_produto"):
            percentual = st.number_input(
                "Percentual de reajuste (%)",
                min_value=-100.0,
                value=0.0,
                step=1.0,
                format="%.2f"
            )
            st.warning(
                "O reajuste será aplicado a todos os produtos."
            )
            confirmar = st.form_submit_button(
                "Confirmar reajuste"
            )

        if confirmar:
            if percentual != 0:
                Service.produto_reajustar(percentual)
                st.success("Preços reajustados com sucesso!")
            else:
                st.error("Informe um percentual diferente de zero.")

class ListarProdutosUI:

    @staticmethod
    def main():
        st.title("Produtos disponíveis")

        produtos = Service.produto_listar()

        if not produtos:
            st.info("Nenhum produto cadastrado.")
            return

        dados = []

        for produto in produtos:
            categoria = Service.categoria_listar_id(
                produto.idCategoria
            )

            dados.append({
                "ID": produto.id,
                "Produto": produto.descricao,
                "Categoria": categoria.descricao
                if categoria else "Sem categoria",
                "Preço": f"R$ {produto.preco:.2f}",
                "Estoque": produto.estoque
            })

        st.dataframe(dados, hide_index=True)

class InserirCarrinhoUI:

    @staticmethod
    def main():
        st.title("Inserir produto no carrinho")

        produtos = [
            p for p in Service.produto_listar()
            if p.estoque > 0
        ]

        if not produtos:
            st.info("Nenhum produto disponível.")
            return

        produto = st.selectbox(
            "Selecione um produto",
            produtos,
            format_func=lambda p: (
                f"{p.descricao} - R$ {p.preco:.2f}"
            )
        )

        st.write(f"Estoque disponível: {produto.estoque}")

        quantidade = st.number_input(
            "Quantidade",
            min_value=1,
            max_value=int(produto.estoque),
            value=1,
            step=1
        )

        if st.button("Adicionar ao carrinho"):
            try:
                Service.carrinho_inserir(
                    st.session_state["carrinho"],
                    produto.id,
                    quantidade
                )

                st.success(
                    "Produto adicionado ao carrinho!"
                )

            except ValueError as erro:
                st.error(str(erro))

class VisualizarCarrinhoUI:

    @staticmethod
    def main():
        st.title("Meu carrinho")

        carrinho = st.session_state["carrinho"]

        if not carrinho:
            st.info("Seu carrinho está vazio.")
            return

        itens = Service.carrinho_listar(carrinho)

        st.dataframe(itens, hide_index=True)

        total = Service.carrinho_total(carrinho)

        st.metric("Valor total", f"R$ {total:.2f}")

        if st.button("Esvaziar carrinho"):
            st.session_state["carrinho"] = {}
            st.rerun()


class ComprarCarrinhoUI:

    @staticmethod
    def main():
        st.title("Comprar carrinho")

        carrinho = st.session_state["carrinho"]
        usuario = st.session_state["usuario"]

        if not carrinho:
            st.info("Seu carrinho está vazio.")
            return

        itens = Service.carrinho_listar(carrinho)

        st.dataframe(itens, hide_index=True)

        total = Service.carrinho_total(carrinho)

        st.metric("Valor total", f"R$ {total:.2f}")

        if st.button("Confirmar compra"):
            try:
                venda = Service.carrinho_comprar(
                    usuario.id, carrinho
                )

                st.success("Compra realizada com sucesso!")

                st.write(f"Número do pedido: {venda.id}")
                st.write(f"Data: {venda.data}")
                st.write(f"Total: R$ {venda.total:.2f}")

            except ValueError as erro:
                st.error(str(erro))

class MinhasComprasUI:

    @staticmethod
    def main():
        st.title("Minhas compras")

        usuario = st.session_state["usuario"]

        vendas = Service.venda_listar_cliente(
            usuario.id
        )

        if not vendas:
            st.info("Você ainda não realizou compras.")
            return

        for venda in reversed(vendas):
            with st.expander(
                f"Pedido {venda.id} - "
                f"{venda.data} - "
                f"R$ {venda.total:.2f}"
            ):
                dados = []

                for item in venda.itens:
                    dados.append({
                        "Produto": item.descricao,
                        "Quantidade": item.quantidade,
                        "Preço": item.preco,
                        "Subtotal": item.subtotal
                    })

                st.dataframe(dados, hide_index=True)

                st.write(
                    f"Valor total: R$ {venda.total:.2f}"
                )

class ListarVendasUI:

    @staticmethod
    def main():
        st.title("Lista de vendas")

        vendas = Service.venda_listar()

        if not vendas:
            st.info("Nenhuma venda realizada.")
            return

        clientes = Service.cliente_listar()

        nomes = {
            cliente.id: cliente.nome
            for cliente in clientes
        }

        st.metric("Quantidade de vendas", len(vendas))

        total = sum(venda.total for venda in vendas)

        st.metric("Total de vendas", f"R$ {total:.2f}")

        for venda in reversed(vendas):
            nome = nomes.get(
                venda.idCliente, "Cliente não encontrado"
            )

            with st.expander(
                f"Pedido {venda.id} - "
                f"{nome} - "
                f"R$ {venda.total:.2f}"
            ):
                st.write(f"Cliente: {nome}")
                st.write(f"Data: {venda.data}")

                dados = []

                for item in venda.itens:
                    dados.append({
                        "Produto": item.descricao,
                        "Quantidade": item.quantidade,
                        "Preço": item.preco,
                        "Subtotal": item.subtotal
                    })

                st.dataframe(dados, hide_index=True)

                st.write(
                    f"Valor total: R$ {venda.total:.2f}"
                )
        

    

        


        



