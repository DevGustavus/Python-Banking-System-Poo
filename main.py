from __future__ import annotations

from abc import ABC, abstractmethod
from datetime import datetime


class Historico:
	def __init__(self) -> None:
		self._transacoes: list[dict[str, str | float]] = []

	@property
	def transacoes(self) -> list[dict[str, str | float]]:
		return self._transacoes

	def adicionar_transacao(self, transacao: "Transacao") -> None:
		self._transacoes.append(
			{
				"tipo": transacao.__class__.__name__,
				"valor": transacao.valor,
				"data": datetime.now().strftime("%d-%m-%Y %H:%M:%S"),
			}
		)


class Conta:
	def __init__(self, numero: int, cliente: "Cliente", agencia: str = "0001") -> None:
		self._saldo = 0.0
		self._numero = numero
		self._agencia = agencia
		self._cliente = cliente
		self._historico = Historico()

	@property
	def saldo(self) -> float:
		return self._saldo

	@property
	def numero(self) -> int:
		return self._numero

	@property
	def agencia(self) -> str:
		return self._agencia

	@property
	def cliente(self) -> "Cliente":
		return self._cliente

	@property
	def historico(self) -> Historico:
		return self._historico

	@classmethod
	def nova_conta(cls, cliente: "Cliente", numero: int) -> "Conta":
		return cls(numero=numero, cliente=cliente)

	def sacar(self, valor: float) -> bool:
		if valor <= 0:
			print("Operacao falhou! Valor informado e invalido.")
			return False

		if valor > self._saldo:
			print("Operacao falhou! Saldo insuficiente.")
			return False

		self._saldo -= valor
		return True

	def depositar(self, valor: float) -> bool:
		if valor <= 0:
			print("Operacao falhou! Valor informado e invalido.")
			return False

		self._saldo += valor
		return True


class ContaCorrente(Conta):
	def __init__(
		self,
		numero: int,
		cliente: "Cliente",
		agencia: str = "0001",
		limite: float = 500.0,
		limite_saques: int = 3,
	) -> None:
		super().__init__(numero=numero, cliente=cliente, agencia=agencia)
		self.limite = limite
		self.limite_saques = limite_saques

	def sacar(self, valor: float) -> bool:
		saques_realizados = sum(
			1 for transacao in self.historico.transacoes if transacao["tipo"] == "Saque"
		)

		if valor > self.limite:
			print("Operacao falhou! O valor do saque excede o limite.")
			return False

		if saques_realizados >= self.limite_saques:
			print("Operacao falhou! Numero maximo de saques excedido.")
			return False

		return super().sacar(valor)


class Cliente:
	def __init__(self, endereco: str) -> None:
		self.endereco = endereco
		self.contas: list[Conta] = []

	def realizar_transacao(self, conta: Conta, transacao: "Transacao") -> None:
		if conta not in self.contas:
			print("Operacao falhou! A conta informada nao pertence ao cliente.")
			return
		transacao.registrar(conta)

	def adicionar_conta(self, conta: Conta) -> None:
		self.contas.append(conta)


class PessoaFisica(Cliente):
	def __init__(self, nome: str, data_nascimento: str, cpf: str, endereco: str) -> None:
		super().__init__(endereco=endereco)
		self.nome = nome
		self.data_nascimento = data_nascimento
		self.cpf = cpf


class Transacao(ABC):
	@property
	@abstractmethod
	def valor(self) -> float:
		raise NotImplementedError

	@abstractmethod
	def registrar(self, conta: Conta) -> None:
		raise NotImplementedError


class Deposito(Transacao):
	def __init__(self, valor: float) -> None:
		self._valor = valor

	@property
	def valor(self) -> float:
		return self._valor

	def registrar(self, conta: Conta) -> None:
		sucesso = conta.depositar(self.valor)
		if sucesso:
			conta.historico.adicionar_transacao(self)
			print("Deposito realizado com sucesso.")


class Saque(Transacao):
	def __init__(self, valor: float) -> None:
		self._valor = valor

	@property
	def valor(self) -> float:
		return self._valor

	def registrar(self, conta: Conta) -> None:
		sucesso = conta.sacar(self.valor)
		if sucesso:
			conta.historico.adicionar_transacao(self)
			print("Saque realizado com sucesso.")


def menu() -> str:
	return input(
		"\n"
		"========= MENU =========\n"
		"[1] Depositar\n"
		"[2] Sacar\n"
		"[3] Extrato\n"
		"[4] Novo usuario\n"
		"[5] Nova conta\n"
		"[6] Listar contas\n"
		"[7] Listar usuarios\n"
		"[0] Sair\n"
		"> "
	).strip().lower()


def filtrar_cliente(cpf: str, clientes: list[PessoaFisica]) -> PessoaFisica | None:
	for cliente in clientes:
		if cliente.cpf == cpf:
			return cliente
	return None


def recuperar_conta_cliente(cliente: PessoaFisica) -> Conta | None:
	if not cliente.contas:
		print("Cliente nao possui conta.")
		return None

	if len(cliente.contas) == 1:
		return cliente.contas[0]

	print("\nContas disponiveis:")
	for conta in cliente.contas:
		print(f"- Agencia: {conta.agencia} | Conta: {conta.numero}")

	try:
		numero = int(input("Informe o numero da conta: "))
	except ValueError:
		print("Numero de conta invalido.")
		return None

	for conta in cliente.contas:
		if conta.numero == numero:
			return conta

	print("Conta nao encontrada para este cliente.")
	return None


def depositar(clientes: list[PessoaFisica]) -> None:
	cpf = input("Informe o CPF do cliente: ").strip()
	cliente = filtrar_cliente(cpf, clientes)

	if not cliente:
		print("Cliente nao encontrado.")
		return

	conta = recuperar_conta_cliente(cliente)
	if not conta:
		return

	try:
		valor = float(input("Informe o valor do deposito: "))
	except ValueError:
		print("Valor invalido.")
		return

	transacao = Deposito(valor)
	cliente.realizar_transacao(conta, transacao)


def sacar(clientes: list[PessoaFisica]) -> None:
	cpf = input("Informe o CPF do cliente: ").strip()
	cliente = filtrar_cliente(cpf, clientes)

	if not cliente:
		print("Cliente nao encontrado.")
		return

	conta = recuperar_conta_cliente(cliente)
	if not conta:
		return

	try:
		valor = float(input("Informe o valor do saque: "))
	except ValueError:
		print("Valor invalido.")
		return

	transacao = Saque(valor)
	cliente.realizar_transacao(conta, transacao)


def exibir_extrato(clientes: list[PessoaFisica]) -> None:
	cpf = input("Informe o CPF do cliente: ").strip()
	cliente = filtrar_cliente(cpf, clientes)

	if not cliente:
		print("Cliente nao encontrado.")
		return

	conta = recuperar_conta_cliente(cliente)
	if not conta:
		return

	print("\n=========== EXTRATO ===========")
	transacoes = conta.historico.transacoes

	if not transacoes:
		print("Nao foram realizadas movimentacoes.")
	else:
		for transacao in transacoes:
			print(
				f"{transacao['data']} | {transacao['tipo']:<8} | "
				f"R$ {transacao['valor']:.2f}"
			)

	print(f"\nSaldo atual: R$ {conta.saldo:.2f}")
	print("================================")


def criar_cliente(clientes: list[PessoaFisica]) -> None:
	cpf = input("Informe o CPF (somente numeros): ").strip()

	if filtrar_cliente(cpf, clientes):
		print("Ja existe cliente com esse CPF.")
		return

	nome = input("Informe o nome completo: ").strip()
	data_nascimento = input("Informe a data de nascimento (dd-mm-aaaa): ").strip()
	endereco = input("Informe o endereco (logradouro, numero - bairro - cidade/UF): ").strip()

	cliente = PessoaFisica(
		nome=nome,
		data_nascimento=data_nascimento,
		cpf=cpf,
		endereco=endereco,
	)
	clientes.append(cliente)
	print("Cliente criado com sucesso.")


def criar_conta(numero_conta: int, clientes: list[PessoaFisica], contas: list[Conta]) -> None:
	cpf = input("Informe o CPF do cliente: ").strip()
	cliente = filtrar_cliente(cpf, clientes)

	if not cliente:
		print("Cliente nao encontrado. Crie o usuario antes da conta.")
		return

	conta = ContaCorrente.nova_conta(cliente=cliente, numero=numero_conta)
	cliente.adicionar_conta(conta)
	contas.append(conta)
	print(f"Conta criada com sucesso. Numero: {conta.numero}")


def listar_contas(contas: list[Conta]) -> None:
	if not contas:
		print("Nao ha contas cadastradas.")
		return

	print("\n========== CONTAS ==========")
	for conta in contas:
		nome = getattr(conta.cliente, "nome", "-")
		cpf = getattr(conta.cliente, "cpf", "-")
		print(
			f"Titular: {nome} | CPF: {cpf} | Agencia: {conta.agencia} | "
			f"Conta: {conta.numero} | Saldo: R$ {conta.saldo:.2f}"
		)


def listar_usuarios(clientes: list[PessoaFisica]) -> None:
	if not clientes:
		print("Nao ha usuarios cadastrados.")
		return

	print("\n========== USUARIOS ==========")
	for cliente in clientes:
		print(
			f"Nome: {cliente.nome} | CPF: {cliente.cpf} | "
			f"Nascimento: {cliente.data_nascimento}"
		)


def main() -> None:
	clientes: list[PessoaFisica] = []
	contas: list[Conta] = []

	while True:
		opcao = menu()

		if opcao == "1":
			depositar(clientes)
		elif opcao == "2":
			sacar(clientes)
		elif opcao == "3":
			exibir_extrato(clientes)
		elif opcao == "4":
			criar_cliente(clientes)
		elif opcao == "5":
			numero_conta = len(contas) + 1
			criar_conta(numero_conta, clientes, contas)
		elif opcao == "6":
			listar_contas(contas)
		elif opcao == "7":
			listar_usuarios(clientes)
		elif opcao == "0":
			print("Encerrando o sistema...")
			break
		else:
			print("Opcao invalida, tente novamente.")


if __name__ == "__main__":
	main()
