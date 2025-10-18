import tkinter as tk
from tkinter import messagebox, scrolledtext
from abc import ABC, abstractmethod

# ----------- MODELO DE DADOS -----------
class Transacao(ABC):
    @abstractmethod
    def registrar(self, conta):
        pass

class Deposito(Transacao):
    def __init__(self, valor):
        self.valor = valor

    def registrar(self, conta):
        pass

class Saque(Transacao):
    def __init__(self, valor):
        self.valor = valor
    def registrar(self, conta):
        pass

class Historico:
    def __init__(self):
        self.transacoes = []

    def adicionar_transacao(self, transacao):
        self.transacoes.append({"tipo": type(transacao).__name__, "valor": getattr(transacao, "valor", 0)})

class Cliente:
    def __init__(self, endereco):
        self.endereco = endereco
        self.contas = []

    def adicionar_conta(self, conta):
        self.contas.append(conta)

    def realizar_transacao(self, conta, transacao):
        if isinstance(transacao, Deposito):
            conta.saldo += transacao.valor
        elif isinstance(transacao, Saque):
            if transacao.valor <= conta.saldo:
                conta.saldo -= transacao.valor
            else:
                return False
        conta.historico.adicionar_transacao(transacao)
        return True

class PessoaFisica(Cliente):
    def __init__(self, endereco, cpf, nome, data_nascimento):
        super().__init__(endereco)
        self.cpf = cpf
        self.nome = nome
        self.data_nascimento = data_nascimento

class Conta:
    def __init__(self, numero, cliente):
        self.saldo = 0
        self.numero = numero
        self.agencia = "0001"
        self.cliente = cliente
        self.historico = Historico()

    @classmethod
    def nova_conta(cls, cliente, numero):
        return cls(numero, cliente)

class ContaCorrente(Conta):
    def __init__(self, numero, cliente, limite=500, limite_saques=3):
        super().__init__(numero, cliente)
        self.limite = limite
        self.limite_saques = limite_saques

    def sacar(self, valor):
        numero_saques = len(
            [t for t in self.historico.transacoes if t["tipo"] == "Saque"]
        )
        if valor > self.limite:
            return False, "Operação falhou! Valor acima do limite."
        if numero_saques >= self.limite_saques:
            return False, "Operação falhou! Número máximo de saques atingido."
        if valor > self.saldo:
            return False, "Operação falhou! Saldo insuficiente."
            
        self.saldo -= valor
        self.historico.adicionar_transacao(Saque(valor))
        return True, "Saque realizado com sucesso!"

    def __str__(self):
        return f"Agência: {self.agencia}\nC/C: {self.numero}\nTitular: {self.cliente.nome}"

# ----------- BANCO -----------
class Banco:
    def __init__(self, gui):
        self.gui = gui
        self.clientes = []
        self.contas = []

    def filtrar_cliente(self, cpf):
        for c in self.clientes:
            if getattr(c, "cpf", None) == cpf:
                return c
        return None

    def recuperar_conta_cliente(self, cliente):
        if not cliente.contas:
            return None
        return cliente.contas[0]

    def depositar(self):
        cpf = self.gui.ask_string("Depósito", "Informe o CPF do cliente:")
        if not cpf:
            return
            
        cliente = self.filtrar_cliente(cpf)
        if not cliente:
            self.gui.show_erro("Cliente não encontrado!")
            return
            
        valor_str = self.gui.ask_string("Depósito", "Informe o valor do depósito:")
        if not valor_str:
            return
            
        try:
            valor = float(valor_str)
            if valor <= 0:
                self.gui.show_erro("Valor deve ser positivo!")
                return
                
            transacao = Deposito(valor)
            conta = self.recuperar_conta_cliente(cliente)
            if not conta:
                self.gui.show_erro("Cliente não possui conta!")
                return
                
            sucesso = cliente.realizar_transacao(conta, transacao)
            if sucesso:
                self.gui.log(f"Depósito de R$ {valor:.2f} realizado com sucesso!")
            else:
                self.gui.show_erro("Erro ao realizar depósito!")
                
        except ValueError:
            self.gui.show_erro("Valor inválido!")

    def sacar(self):
        cpf = self.gui.ask_string("Saque", "Informe o CPF do cliente:")
        if not cpf:
            return
            
        cliente = self.filtrar_cliente(cpf)
        if not cliente:
            self.gui.show_erro("Cliente não encontrado!")
            return
            
        conta = self.recuperar_conta_cliente(cliente)
        if not conta:
            self.gui.show_erro("Cliente não possui conta!")
            return
            
        valor_str = self.gui.ask_string("Saque", "Informe o valor do saque:")
        if not valor_str:
            return
            
        try:
            valor = float(valor_str)
            if valor <= 0:
                self.gui.show_erro("Valor deve ser positivo!")
                return
                
            sucesso, mensagem = conta.sacar(valor)
            if sucesso:
                self.gui.log(f"Saque de R$ {valor:.2f} realizado com sucesso!")
            else:
                self.gui.show_erro(mensagem)
                
        except ValueError:
            self.gui.show_erro("Valor inválido!")

    def exibir_extrato(self):
        cpf = self.gui.ask_string("Extrato", "Informe o CPF do cliente:")
        if not cpf:
            return
            
        cliente = self.filtrar_cliente(cpf)
        if not cliente:
            self.gui.show_erro("Cliente não encontrado!")
            return
            
        conta = self.recuperar_conta_cliente(cliente)
        if not conta:
            self.gui.show_erro("Cliente não possui conta!")
            return
            
        self.gui.log("=" * 40)
        self.gui.log("EXTRATO BANCÁRIO")
        self.gui.log("=" * 40)
        
        if not conta.historico.transacoes:
            self.gui.log("Nenhuma movimentação realizada")
        else:
            for transacao in conta.historico.transacoes:
                self.gui.log(f"{transacao['tipo']}: R$ {transacao['valor']:.2f}")
                
        self.gui.log(f"\nSaldo atual: R$ {conta.saldo:.2f}")
        self.gui.log("=" * 40)

    def criar_cliente(self):
        cpf = self.gui.ask_string("Novo Cliente", "Informe o CPF:")
        if not cpf:
            return
            
        if self.filtrar_cliente(cpf):
            self.gui.show_erro("Cliente já existe!")
            return
            
        nome = self.gui.ask_string("Novo Cliente", "Informe o nome completo:")
        if not nome:
            return
            
        data_nascimento = self.gui.ask_string("Novo Cliente", "Data de nascimento (dd/mm/aaaa):")
        if not data_nascimento:
            return
            
        endereco = self.gui.ask_string("Novo Cliente", "Informe o endereço:")
        if not endereco:
            return
            
        cliente = PessoaFisica(endereco, cpf, nome, data_nascimento)
        self.clientes.append(cliente)
        self.gui.log(f"Cliente {nome} criado com sucesso!")

    def criar_conta(self):
        cpf = self.gui.ask_string("Nova Conta", "Informe o CPF do cliente:")
        if not cpf:
            return
            
        cliente = self.filtrar_cliente(cpf)
        if not cliente:
            self.gui.show_erro("Cliente não encontrado!")
            return
            
        numero_conta = self.gui.ask_string("Nova Conta", "Informe o número da conta:")
        if not numero_conta:
            return
            
        # Verifica se a conta já existe
        for conta_existente in self.contas:
            if conta_existente.numero == numero_conta:
                self.gui.show_erro("Número de conta já existe!")
                return
                
        conta = ContaCorrente(numero_conta, cliente)
        self.contas.append(conta)
        cliente.contas.append(conta)
        self.gui.log(f"Conta {numero_conta} criada com sucesso para {cliente.nome}!")

    def listar_contas(self):
        if not self.contas:
            self.gui.log("Nenhuma conta cadastrada no sistema.")
            return
            
        self.gui.log("=" * 50)
        self.gui.log("LISTA DE CONTAS CADASTRADAS")
        self.gui.log("=" * 50)
        
        for i, conta in enumerate(self.contas, 1):
            self.gui.log(f"Conta #{i}:")
            self.gui.log(str(conta))
            self.gui.log(f"Saldo: R$ {conta.saldo:.2f}")
            self.gui.log("-" * 30)
            
        self.gui.log(f"Total de contas: {len(self.contas)}")

# ----------- INTERFACE GRÁFICA -----------
class BancoGUI:
    def __init__(self, root):
        self.root = root
        self.banco = Banco(self)
        self.setup_ui()
        
    def setup_ui(self):
        self.root.title("Sistema Bancário - POO")
        self.root.geometry("600x700")
        self.root.configure(bg='#f0f0f0')
        
        # Frame principal
        main_frame = tk.Frame(self.root, bg='#f0f0f0', padx=20, pady=20)
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Título
        title_label = tk.Label(
            main_frame, 
            text="🏦 Sistema Bancário", 
            font=('Arial', 16, 'bold'),
            bg='#f0f0f0',
            fg='#2c3e50',
        )
        title_label.pack(pady=(0, 20))
        
        # Frame dos botões
        button_frame = tk.Frame(main_frame, bg='#f0f0f0')
        button_frame.pack(fill=tk.X, pady=(0, 20))
        
        # Botões
        buttons = [
            ("💰 Depositar",     self.banco.depositar),
            ("💸 Sacar",         self.banco.sacar),
            ("📊 Extrato",       self.banco.exibir_extrato),
            ("👤 Novo Cliente",  self.banco.criar_cliente),
            ("🏦 Nova Conta",    self.banco.criar_conta),
            ("📋 Listar Contas", self.banco.listar_contas),
        ]
        
        for i, (text, command) in enumerate(buttons):
            btn = tk.Button(
                button_frame,
                text=text,
                command=command,
                font=('Arial', 10),
                bg='#3498db',
                fg='white',
                relief=tk.RAISED,
                bd=2,
                width=15,
                height=2
            )
            btn.grid(row=i//3, column=i%3, padx=5, pady=5, sticky='ew')
            
        # Configurar grid para expandir
        for i in range(3):
            button_frame.columnconfigure(i, weight=1)
        
        # Área de log
        log_label = tk.Label(
            main_frame,
            text="Log do Sistema:",
            font=('Arial', 11, 'bold'),
            bg='#f0f0f0',
            fg='#2c3e50'
        )
        log_label.pack(anchor='w', pady=(10, 5))
        
        self.log_area = scrolledtext.ScrolledText(
            main_frame,
            wrap=tk.WORD,
            width=70,
            height=15,
            font=('Consolas', 9),
            bg='#2c3e50',
            fg='#ecf0f1',
            insertbackground='white'
        )
        self.log_area.pack(fill=tk.BOTH, expand=True)
        
        # Botão limpar log
        clear_btn = tk.Button(
            main_frame,
            text="🧹 Limpar Log",
            command=self.clear_log,
            font=('Arial', 9),
            bg='#e74c3c',
            fg='white'
        )
        clear_btn.pack(pady=(5, 0))
        
        # Mensagem inicial
        self.log("Sistema bancário iniciado. Bem-vindo!")
        
    def ask_string(self, title, prompt):
        dialog = tk.Toplevel(self.root)
        dialog.title(title)
        dialog.geometry("400x150")
        dialog.configure(bg='#f0f0f0')
        dialog.transient(self.root)
        dialog.grab_set()
        
        result = [None] 
        
        tk.Label(dialog, text=prompt, bg='#f0f0f0', font=('Arial', 10)).pack(pady=10)
        
        entry = tk.Entry(dialog, width=40, font=('Arial', 10))
        entry.pack(pady=5)
        entry.focus()
        
        def on_ok():
            result[0] = entry.get()
            dialog.destroy()
            
        def on_cancel():
            result[0] = None
            dialog.destroy()
            
        def on_enter(event):
            on_ok()
        
        entry.bind('<Return>', on_enter)
        
        button_frame = tk.Frame(dialog, bg='#f0f0f0')
        button_frame.pack(pady=10)
        
        tk.Button(button_frame, text="OK", command=on_ok, width=10, bg='#27ae60', fg='white').pack(side=tk.LEFT, padx=5)
        tk.Button(button_frame, text="Cancelar", command=on_cancel, width=10, bg='#95a5a6', fg='white').pack(side=tk.LEFT, padx=5)
        
        self.root.wait_window(dialog)
        return result[0]
    
    def show_erro(self, mensagem):
        messagebox.showerror("Erro", mensagem)
        
    def log(self, mensagem):
        self.log_area.insert(tk.END, mensagem + "\n")
        self.log_area.see(tk.END)
        self.root.update()
        
    def clear_log(self):
        self.log_area.delete(1.0, tk.END)
        self.log("Log limpo.")

# ----------- MAIN -----------
def main():
    root = tk.Tk()
    BancoGUI(root)
    root.mainloop()

if __name__ == "__main__":
    main()
