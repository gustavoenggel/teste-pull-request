from enum import Enum
import os
import random
import time


# ==============================================================================
# 1. ESTADOS DAS MÁQUINAS & CLASSE PRODUTO
# ==============================================================================
class MachineStatus(Enum):
    IDLE = "💤 PARADA"
    WORKING = "⚙️ OPERANDO"
    BROKEN = "💥 QUEBRADA"


class Product:
    """Representa um item na linha de montagem."""

    def __init__(self, name: str, raw_value: float = 50.0):
        self.id = random.randint(1000, 9999)
        self.name = name
        self.value = raw_value
        self.quality = 100.0
        self.defective = False
        self.history = ["Matéria-Prima Extraída"]

    def add_step(self, step_description: str):
        self.history.append(step_description)


# ==============================================================================
# 2. CLASSE BASE MODIFICÁVEL (BaseMachine)
# ==============================================================================
class BaseMachine:
    """Classe Base para qualquer máquina industrial.

    Sobrescreva o método `process()` para criar novos comportamentos!
    """

    def __init__(
        self, name: str, cycle_time: int = 3, breakdown_chance: float = 0.05
    ):
        self.name = name
        self.cycle_time = cycle_time  # Ticks necessários para processar 1 item
        self.breakdown_chance = breakdown_chance  # Chance de falha mecânica

        self.input_queue = []
        self.output_queue = []
        self.current_item = None
        self.progress = 0
        self.status = MachineStatus.IDLE
        self.items_processed = 0

    def receive_item(self, item: Product):
        self.input_queue.append(item)

    def tick(self):
        """Avança 1 ciclo de tempo na máquina."""
        # Se a máquina estiver quebrada, tenta reparo automático
        if self.status == MachineStatus.BROKEN:
            if random.random() < 0.35:  # 35% de chance de conserto por tick
                self.status = MachineStatus.IDLE
            return

        # Risco aleatório de falha mecânica durante o trabalho
        if (
            self.status == MachineStatus.WORKING
            and random.random() < self.breakdown_chance
        ):
            self.status = MachineStatus.BROKEN
            return

        # Pega novo item se estiver livre
        if self.current_item is None:
            if self.input_queue:
                self.current_item = self.input_queue.pop(0)
                self.progress = 0
                self.status = MachineStatus.WORKING
            else:
                self.status = MachineStatus.IDLE
                return

        # Processamento do produto
        if self.status == MachineStatus.WORKING:
            self.progress += 1
            if self.progress >= self.cycle_time:
                # Concluiu o ciclo do produto
                self.process(self.current_item)
                self.output_queue.append(self.current_item)
                self.items_processed += 1
                self.current_item = None
                self.status = MachineStatus.IDLE

    def process(self, item: Product):
        """Método feito para ser customizado nas subclasses."""
        item.add_step(f"Processado em {self.name}")


# ==============================================================================
# 3. SUBCLASSES CUSTOMIZADAS DE MÁQUINAS
# ==============================================================================


class ExtractorUnit(BaseMachine):
    """Alimenta a fábrica gerando matéria-prima no início da esteira."""

    def __init__(self, name="1. Extrator de Liga Metal"):
        super().__init__(name, cycle_time=2, breakdown_chance=0.02)

    def tick(self):
        if not self.input_queue and self.current_item is None:
            raw_item = Product(name="Placa de Liga Metálica", raw_value=80.0)
            self.receive_item(raw_item)
        super().tick()


class LaserCutter(BaseMachine):
    """Corta o metal. Adiciona valor ao produto, mas pode gerar defeito."""

    def __init__(self, name="2. Cortadora Laser CNC"):
        super().__init__(name, cycle_time=3, breakdown_chance=0.06)

    def process(self, item: Product):
        item.name = f"Chassi Usinado #{item.id}"
        item.value += 150.0

        # 12% de chance do corte gerar imperfeição
        if random.random() < 0.12:
            item.defective = True
            item.quality -= 40.0
        item.add_step("Corte e Usinagem CNC")


class RoboticWelder(BaseMachine):
    """Solda os componentes e melhora o valor de venda."""

    def __init__(self, name="3. Célula de Solda Robotizada"):
        super().__init__(name, cycle_time=4, breakdown_chance=0.08)

    def process(self, item: Product):
        item.value += 200.0
        item.add_step("Soldagem Robotizada")


class QualityControlAI(BaseMachine):
    """Inspeciona peças. Se houver defeito, envia para a sucata."""

    def __init__(self, name="4. Visão Computacional (QA)"):
        super().__init__(name, cycle_time=1, breakdown_chance=0.01)

    def process(self, item: Product):
        if item.defective or item.quality < 70.0:
            item.add_step("REJEITADO - Enviado para Sucata")
            item.value = 15.0  # Valor residual de sucata
        else:
            item.add_step("Aprovado no Controle de Qualidade")


class PackagingUnit(BaseMachine):
    """Embala e finaliza o produto pronto para venda."""

    def __init__(self, name="5. Embaladora Automática"):
        super().__init__(name, cycle_time=2, breakdown_chance=0.03)

    def process(self, item: Product):
        if not item.defective:
            item.name = f"Motor Industrial Premium #{item.id}"
            item.value *= 1.3  # Bônus de marca e embalagem
        item.add_step("Embalado para Distribuição")


# ==============================================================================
# 4. ORQUESTRADOR DA FÁBRICA (Engine)
# ==============================================================================


class FactoryFloor:

    def __init__(self):
        # Linha de montagem em sequência
        self.machines = [
            ExtractorUnit(),
            LaserCutter(),
            RoboticWelder(),
            QualityControlAI(),
            PackagingUnit(),
        ]
        self.warehouse = []  # Estoque de produtos prontos
        self.scrap_heap = []  # Sucata / Rejeitados
        self.total_revenue = 0.0

    def step(self):
        # 1. Roda o ciclo de cada máquina
        for machine in self.machines:
            machine.tick()

        # 2. Logística da Esteira (Move itens de uma máquina para a próxima)
        for i in range(len(self.machines) - 1):
            source = self.machines[i]
            target = self.machines[i + 1]

            if source.output_queue:
                item = source.output_queue.pop(0)

                # Se o QA reprovou, vai direto para a sucata
                if "REJEITADO" in item.history[-1]:
                    self.scrap_heap.append(item)
                else:
                    target.receive_item(item)

        # 3. Coleta produtos finalizados na última máquina
        last_machine = self.machines[-1]
        if last_machine.output_queue:
            finished_item = last_machine.output_queue.pop(0)
            self.warehouse.append(finished_item)
            self.total_revenue += finished_item.value

    def render(self, tick_count: int):
        os.system("cls" if os.name == "nt" else "clear")
        print("═" * 82)
        print(
            f" 🏭  PAINEL DE TELEMETRIA - INDÚSTRIA 4.0  | Tempo Decorrido: {tick_count}s"
        )
        print("═" * 82)

        # Status das Máquinas
        print("\n⚙️  STATUS DA LINHA DE MONTAGEM:\n")
        for m in self.machines:
            # Barra visual de progresso
            if m.status == MachineStatus.WORKING:
                completed = int((m.progress / m.cycle_time) * 10)
                bar = f"[{'█' * completed}{'░' * (10 - completed)}]"
            else:
                bar = "[──────────]"

            print(
                f" ▸ {m.name:<32} | {m.status.value:<12} | "
                f"Fila: {len(m.input_queue):<2} | Progresso: {bar} | Total Prontos: {m.items_processed}"
            )

        print("\n" + "─" * 82)

        # KPIs Industriais
        print("📊 INDICADORES DE DESEMPENHO (KPIs):")
        print(f" • Unidades Estocadas (Prontas) : {len(self.warehouse)} un")
        print(f" • Unidades Refugadas (Sucata)  : {len(self.scrap_heap)} un")
        print(f" • Faturamento Total Gerado     : R$ {self.total_revenue:,.2f}")

        # Exibição dos últimos produtos estocados
        print("\n📦 ÚLTIMOS PRODUTOS REGISTRADOS NO ARMAZÉM:")
        if self.warehouse:
            for item in self.warehouse[-3:]:
                print(
                    f"  [ID #{item.id}] {item.name:<32} | Valor Final: R$ {item.value:,.2f} | Qualidade: {item.quality:.0f}%"
                )
        else:
            print("  (Iniciando esteira e carregando produtos...)")

        print("═" * 82)
        print("Pressione Ctrl + C para encerrar a simulação.")


# ==============================================================================
# EXECUÇÃO PRINCIPAL
# ==============================================================================
if __name__ == "__main__":
    factory = FactoryFloor()
    ticks = 0
    try:
        while True:
            ticks += 1
            factory.step()
            factory.render(ticks)
            time.sleep(0.4)  # Velocidade da simulação
    except KeyboardInterrupt:
        print("\n\n🏭 Simulação industrial interrompida com sucesso!")

class AutomatedPainter(BaseMachine):
    """Aplica pintura eletrostática e acabamento ao produto."""

    def __init__(self, name="3.5. Cabine de Pintura UV"):
        super().__init__(name, cycle_time=2, breakdown_chance=0.03)

    def process(self, item: Product):
        item.value += 120.0
        item.quality = min(100.0, item.quality + 10.0)  # Melhora a qualidade do acabamento
        item.add_step("Pintura e Acabamento UV Aplicados")

class ReworkStation(BaseMachine):
    """Tenta corrigir peças defeituosas para evitar que virem sucata."""

    def __init__(self, name="3.8. Célula de Retrabalho"):
        super().__init__(name, cycle_time=5, breakdown_chance=0.04)

    def process(self, item: Product):
        if item.defective:
            # 70% de chance de conseguir consertar a peça
            if random.random() < 0.70:
                item.defective = False
                item.quality = 75.0  # Recupera a qualidade parcial
                item.value += 50.0
                item.add_step("Defeito Corrigido no Retrabalho")
            else:
                item.add_step("Falha na Tentativa de Retrabalho")
        else:
            item.add_step("Inspeção Passiva (Sem Defeitos)")

class LaserEngraver(BaseMachine):
    """Grava QR Code e chip RFID para rastreabilidade de lote."""

    def __init__(self, name="1.5. Gravadora RFID/QR Code"):
        super().__init__(name, cycle_time=1, breakdown_chance=0.01)

    def process(self, item: Product):
        item.value += 30.0
        item.add_step(f"QR Code/RFID Gravado [Lote #{random.randint(100, 999)}]")

class FactoryFloor:

    def __init__(self):
        # Linha de montagem atualizada com as novas máquinas
        self.machines = [
            ExtractorUnit(),
            LaserCutter(),
            RoboticWelder(),
            AutomatedPainter(),  # <-- Nova máquina inserida aqui
            QualityControlAI(),
            PackagingUnit(),
        ]
        self.warehouse = []
        self.scrap_heap = []
        self.total_revenue = 0.0