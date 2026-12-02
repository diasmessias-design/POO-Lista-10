import hashlib
import secrets
import hmac

from model import Cliente, Categoria, Produto
from model import ClienteDAO, CategoriaDAO, ProdutoDAO
from model import Venda, VendaItem, VendaDAO
from datetime import datetime

class Service:

    @staticmethod
    def senha_gerar_hash(senha):
        salt = secrets.token_hex(16)

        hash_senha = hashlib.pbkdf2_hmac(
            "sha256",
            senha.encode("utf-8"),
            bytes.fromhex(salt),
            600000
        ).hex()

        return salt + ":" + hash_senha

    @staticmethod
    def senha_verificar(senha, senha_armazenada):
        if not senha_armazenada:
            return False

        salt, hash_original = senha_armazenada.split(":")
        hash_senha = hashlib.pbkdf2_hmac(
            "sha256",
            senha.encode("utf-8"),
            bytes.fromhex(salt),
            600000
        ).hex()

        return hmac.compare_digest(
            hash_senha, hash_original
        )

    @staticmethod
    def cliente_inserir(nome, email, fone, senha=""):
        email = email.strip().lower()

        for cliente in ClienteDAO.listar():
            if cliente.email.strip().lower() == email:
                raise ValueError("E-mail já cadastrado!")

        senha_hash = ""

        if senha:
            senha_hash = Service.senha_gerar_hash(senha)

        cliente = Cliente(
            0, nome, email, fone, senha_hash
        )

        ClienteDAO.inserir(cliente)
        

    @staticmethod
    def cliente_listar():
        return ClienteDAO.listar()

    @staticmethod
    def cliente_listar_id(id):
        return ClienteDAO.listar_id(id)

    @staticmethod
    def cliente_atualizar(id, nome, email, fone):
        cliente = ClienteDAO.listar_id(id)

        if cliente is not None:
            email = email.strip().lower()

            if email == "admin" or cliente.email == "admin":
                if email != cliente.email:
                    raise ValueError(
                        "Não é permitido alterar o perfil admin!"
                    )

            for c in ClienteDAO.listar():
                if c.id != id and c.email.strip().lower() == email:
                    raise ValueError("E-mail já cadastrado!")

            cliente_atualizado = Cliente(
                id, nome, email, fone, cliente.senha
            )

            ClienteDAO.atualizar(cliente_atualizado)

    @staticmethod
    def cliente_excluir(id):
        cliente = ClienteDAO.listar_id(id)

        if cliente is None:
            raise ValueError("Cliente não encontrado!")

        if cliente.email.strip().lower() == "admin":
            raise ValueError(
                "Não é permitido excluir o administrador!"
            )

        for venda in VendaDAO.listar():
            if venda.idCliente == id:
                raise ValueError(
                    "Não é permitido excluir um cliente "
                    "que possui compras realizadas!"
                )

        ClienteDAO.excluir(id)
    @staticmethod
    def cliente_autenticar(email, senha):
        email = email.strip().lower()

        if not senha:
            return None

        for cliente in ClienteDAO.listar():
            if cliente.email.strip().lower() == email:
                if Service.senha_verificar(
                    senha, cliente.senha
                ):
                    return cliente

        return None

    @staticmethod
    def cliente_abrir_conta(nome, email, fone, senha):
        email = email.strip().lower()

        if email == "admin":
            raise ValueError("E-mail reservado!")

        if not nome.strip() or not email or not fone.strip():
            raise ValueError("Preencha todos os campos!")

        if len(senha) < 6:
            raise ValueError(
                "A senha deve possuir pelo menos 6 caracteres!"
            )

        Service.cliente_inserir(nome, email, fone, senha)

    @staticmethod
    def categoria_inserir(descricao):
        categoria = Categoria(0, descricao)
        CategoriaDAO.inserir(categoria)

    @staticmethod
    def categoria_listar():
        return CategoriaDAO.listar()

    @staticmethod
    def categoria_listar_id(id):
        return CategoriaDAO.listar_id(id)

    @staticmethod
    def categoria_atualizar(id, descricao):
        categoria = CategoriaDAO.listar_id(id)

        if categoria is not None:
            categoria_atualizada = Categoria(id, descricao)
            CategoriaDAO.atualizar(categoria_atualizada)

    @staticmethod
    def categoria_excluir(id):
        CategoriaDAO.excluir(id)

    @staticmethod
    def produto_inserir(descricao, preco, estoque, idCategoria):
        produto = Produto(0, descricao, preco, estoque, idCategoria)
        ProdutoDAO.inserir(produto)

    @staticmethod
    def produto_listar():
        return ProdutoDAO.listar()

    @staticmethod
    def produto_listar_id(id):
        return ProdutoDAO.listar_id(id)

    @staticmethod
    def produto_atualizar(id, descricao, preco, estoque, idCategoria):
        produto = ProdutoDAO.listar_id(id)

        if produto is not None:
            produto_atualizado = Produto(id, descricao, preco, estoque, idCategoria)
            ProdutoDAO.atualizar(produto_atualizado)

    @staticmethod
    def produto_excluir(id):
        ProdutoDAO.excluir(id)

    @staticmethod
    def produto_reajustar(percentual):
        if percentual < -100:
            return

        produtos = ProdutoDAO.listar()

        for produto in produtos:
            produto.preco = round(produto.preco * (1 + percentual / 100), 2)
            ProdutoDAO.atualizar(produto)


    @staticmethod
    def carrinho_inserir(carrinho, id_produto, quantidade):
        produto = ProdutoDAO.listar_id(id_produto)

        if produto is None:
            raise ValueError("Produto não encontrado!")

        if quantidade <= 0:
            raise ValueError("Quantidade inválida!")

        quantidade_atual = carrinho.get(id_produto, 0)
        quantidade_total = quantidade_atual + quantidade

        if quantidade_total > produto.estoque:
            raise ValueError("Estoque insuficiente!")

        carrinho[id_produto] = quantidade_total


    @staticmethod
    def carrinho_listar(carrinho):
        itens = []

        for id_produto, quantidade in carrinho.items():
            produto = ProdutoDAO.listar_id(id_produto)

            if produto is not None:
                itens.append({
                    "Produto": produto.descricao,
                    "Quantidade": quantidade,
                    "Preço": produto.preco,
                    "Subtotal": round(
                        produto.preco * quantidade, 2
                    )
                })

        return itens

    @staticmethod
    def carrinho_total(carrinho):
        itens = Service.carrinho_listar(carrinho)

        return round(
            sum(item["Subtotal"] for item in itens), 2
        )

    @staticmethod
    def carrinho_comprar(id_cliente, carrinho):
        if not carrinho:
            raise ValueError("O carrinho está vazio!")

        cliente = ClienteDAO.listar_id(id_cliente)

        if cliente is None:
            raise ValueError("Cliente não encontrado!")

        if cliente.email == "admin":
            raise ValueError("Operação não permitida!")

        itens = []
        produtos = ProdutoDAO.listar()

        for id_produto, quantidade in carrinho.items():
            produto = next(
                (p for p in produtos if p.id == id_produto),
                None
            )

            if produto is None:
                raise ValueError("Produto não encontrado!")

            if quantidade <= 0:
                raise ValueError("Quantidade inválida!")

            if quantidade > produto.estoque:
                raise ValueError(
                    f"Estoque insuficiente: {produto.descricao}"
                )

            item = VendaItem(
                produto.id,
                produto.descricao,
                quantidade,
                produto.preco
            )

            itens.append(item)

        data = datetime.now().strftime("%d/%m/%Y %H:%M:%S")

        venda = Venda(
            0, id_cliente, data, itens
        )

        for produto in produtos:
            if produto.id in carrinho:
                produto.estoque -= carrinho[produto.id]

        ProdutoDAO.salvar(produtos)
        VendaDAO.inserir(venda)

        carrinho.clear()

        return venda

    @staticmethod
    def venda_listar_cliente(id_cliente):
        return [
            venda for venda in VendaDAO.listar()
            if venda.idCliente == id_cliente
        ]

    @staticmethod
    def venda_listar():
        return VendaDAO.listar()


    
    
