import os
import random
import uuid

from app.enums.games_enum import GamesEnum
from app.enums.strategy_enum import StrategyEnum

from app.factories.game_config_emotion_factory import GameConfigEmotionFactory
from app.factories.game_config_factory import GameConfigFactory
from app.factories.game_factory import GameFactory
from app.factories.game_strategy_factory import GameStrategyFactory
from app.factories.game_translation_factory import GameTranslationFactory


class GamesSeeder:
    def __init__(
        self,
        game_factory: GameFactory,
        translation_factory: GameTranslationFactory,
        game_strategy_factory: GameStrategyFactory,
        game_config_factory: GameConfigFactory,
        game_config_emotion_factory: GameConfigEmotionFactory,
    ) -> None:
        self.game_factory = game_factory
        self.translation_factory = translation_factory
        self.game_strategy_factory = game_strategy_factory
        self.game_config_factory = game_config_factory
        self.game_config_emotion_factory = game_config_emotion_factory

    def seed(self) -> None:
        game = self.game_factory.create(name=GamesEnum.PRISONER)
        self.translation_factory.create(
            game_id=game.id,
            language="en",
            title="Prisoner's dilemma",
            description="""
            Premise: Two members of a criminal gang are arrested and imprisoned. Each prisoner is in solitary confinement with no means of speaking to or exchanging messages with the other. The police admit they don't have enough evidence to convict the pair on the principal charge. They plan to sentence both to a year in prison on a lesser charge. Simultaneously, the police offer each prisoner a Faustian bargain. If he testifies against his partner, he will go free while the partner will get three years in prison on the main charge. Oh, yes, there is a catch ... If both prisoners testify against each other, both will be sentenced to two years in jail. The prisoners are given a little time to think this over, but in no case may either learn what the other has decided until he has irrevocably made his decision. Each is informed that the other prisoner is being offered the very same deal. Each prisoner is concerned only with his own welfare—with minimizing his own prison sentence.

            This leads to three different possible outcomes for prisoners A and B:

            - If A and B both remain silent (cooperate option), they will each serve one year in prison.
            - If one testifies against the other (deflect option) but the other doesn’t (cooperate option), the one testifying will be set free while the other serves three years in prison.
            - If A and B testify against each other (deflect option), they will each serve two years.
            """,
        )
        self.translation_factory.create(
            game_id=game.id,
            language="ru",
            title="Дилемма заключенного",
            description="""
            Сюжет: Двое членов преступной группировки арестованы и заключены в тюрьму. Каждый заключенный находится в одиночной камере, не имея возможности разговаривать или обмениваться сообщениями друг с другом. Полиция признает, что у них недостаточно улик, чтобы осудить эту пару по основному обвинению. Они планируют приговорить обоих к году тюремного заключения по менее тяжкому обвинению. Одновременно полиция предлагает каждому заключенному фаустовскую сделку. Если он даст показания против своего напарника, он выйдет на свободу, в то время как напарник получит три года тюрьмы по основному обвинению. О, да, тут есть одна загвоздка... Если оба заключенных будут свидетельствовать друг против друга, оба будут приговорены к двум годам тюремного заключения. Заключенным дается немного времени на обдумывание, но ни в коем случае ни один из них не должен узнавать, что решил другой, пока он окончательно не примет свое решение. Каждому из них сообщается, что другому заключенному предлагается точно такая же сделка. Каждый заключенный заботится только о своем собственном благополучии — о том, чтобы свести к минимуму свой тюремный срок.

            Это приводит к трем различным возможным исходам для заключенных А и В:

            - Если А и В оба будут хранить молчание (вариант сотрудничества), каждый из них проведет в тюрьме по одному году.
            - Если один дает показания против другого (вариант уклонения), а другой нет (вариант сотрудничества), то один из давших показания будет освобожден, в то время как другой отбудет три года тюремного заключения.
            - Если А и В дадут показания друг против друга (вариант отвода), каждый из них отсидит по два года.
            """,
        )

        self._create_prisoner_strategies(game.id)
        self._create_game_configs(game.id)

        game = self.game_factory.create(name=GamesEnum.BOS)
        self.translation_factory.create(
            game_id=game.id,
            language="en",
            title="Battle of the sexes",
            description="""
            Premise: A couple plans to spend their evening together but has differing preferences for how they would like to spend their time. One prefers to attend a football game, while the other prefers to go to an opera. Both strongly value spending time together over attending their preferred activity alone. However, they are unable to communicate with each other in advance to coordinate their plans. Each must independently decide which event to attend, knowing that their enjoyment will be maximized if they choose the same event, even if it isn’t their personal preference.

            This leads to the following possible outcomes for the couple:

            - If both choose the football game, they spend the evening together, and the football enthusiast enjoys it the most, while the opera enthusiast enjoys it moderately.
            - If both choose the opera, they spend the evening together, and the opera enthusiast enjoys it the most, while the football enthusiast enjoys it moderately.
            - If one chooses the football game and the other chooses the opera, they spend the evening apart and each has a disappointing outcome.
            """,
        )
        self.translation_factory.create(
            game_id=game.id,
            language="ru",
            title="Битва полов",
            description="""
            Сюжет: Пара планирует провести вечер вместе, но у них разные предпочтения в отношении того, как они хотели бы провести время. Один предпочитает посетить футбольный матч, в то время как другой предпочитает пойти в оперу. Оба больше ценят совместное времяпрепровождение, чем посещение своих любимых мероприятий в одиночку. Однако они не могут заранее связаться друг с другом, чтобы согласовать свои планы. Каждый должен самостоятельно решить, какое мероприятие посетить, зная, что их удовольствие будет максимальным, если они выберут одно и то же мероприятие, даже если это не является их личным предпочтением.

            Это приводит к следующим возможным результатам для пары:

            - Если оба выбирают футбольный матч, они проводят вечер вместе, и любителю футбола это доставляет наибольшее удовольствие, в то время как любителю оперы - умеренное.
            - Если оба выберут оперу, они проведут вечер вместе, и любителю оперы это понравится больше всего, а любителю футбола - умеренно.
            - Если один выберет футбольный матч, а другой - оперу, они проведут вечер порознь, и результат каждого из них разочарует.
            """,
        )
        self._create_bos_strategies(game.id)
        self._create_game_configs(game.id)

        # Kuhn Poker
        game = self.game_factory.create(name=GamesEnum.KUHN)
        self.translation_factory.create(
            game_id=game.id,
            language="en",
            title="Kuhn Poker",
            description="""
            Kuhn Poker is a simplified poker game designed by Harold Kuhn. It uses only 3 cards: Jack, Queen, and King. Each player is dealt one card and places an ante (1 chip) into the pot.

            The game proceeds as follows:
            - Player 1 acts first and can either CHECK (pass) or BET (add 1 chip).
            - If Player 1 checks, Player 2 can CHECK (go to showdown) or BET.
            - If either player bets, the other can FOLD (forfeit) or CALL (match the bet).

            At showdown, the player with the higher card wins the pot. Card ranking: King > Queen > Jack.

            This game is often used in game theory to study bluffing and optimal strategies.
            """,
        )
        self.translation_factory.create(
            game_id=game.id,
            language="ru",
            title="Кун Покер",
            description="""
            Кун Покер - упрощённая покерная игра, разработанная Гарольдом Куном. В ней используются только 3 карты: Валет, Дама и Король. Каждому игроку сдаётся одна карта, и каждый вносит анте (1 фишку) в банк.

            Игра проходит следующим образом:
            - Игрок 1 ходит первым и может либо ЧЕК (пас), либо СТАВКА (добавить 1 фишку).
            - Если Игрок 1 делает чек, Игрок 2 может ЧЕК (идти на вскрытие) или СТАВКА.
            - Если кто-либо делает ставку, другой может СБРОС (сдаться) или КОЛЛ (уравнять ставку).

            При вскрытии побеждает игрок с более старшей картой. Ранг карт: Король > Дама > Валет.

            Эта игра часто используется в теории игр для изучения блефа и оптимальных стратегий.
            """,
        )
        # Kuhn Poker doesn't use static strategies like other games
        # Payoffs are calculated dynamically based on actions and cards
        self._create_game_configs(game.id)

        # Liar's Dice
        game = self.game_factory.create(name=GamesEnum.LIARS_DICE)
        self.translation_factory.create(
            game_id=game.id,
            language="en",
            title="Liar's Dice",
            description="""
            Liar's Dice is a game of bluffing and probability for two players. Each player secretly rolls their dice, and players take turns making bids about how many dice of a certain value are on the table (combined between both players).

            The game proceeds as follows:
            - Each player starts with 2 dice and rolls them secretly.
            - Players take turns making bids. A bid consists of a quantity and a face value (e.g., "3 fours" means at least 3 dice showing 4).
            - Each new bid must be higher than the previous one (more dice, or same quantity with higher face value).
            - Instead of bidding, a player can call "Liar!" to challenge the current bid.
            - When challenged, all dice are revealed. If the actual count meets or exceeds the bid, the challenger loses a die. Otherwise, the bidder loses a die.

            Special Rule: 6s are wild and count as any face value.

            The game continues until one player has no dice left. The player with dice remaining wins.
            """,
        )
        self.translation_factory.create(
            game_id=game.id,
            language="ru",
            title="Кости лжеца",
            description="""
            Кости лжеца - игра в блеф и вероятность для двух игроков. Каждый игрок тайно бросает свои кости, а затем игроки по очереди делают ставки о том, сколько костей с определённым значением находится на столе (у обоих игроков вместе).

            Игра проходит следующим образом:
            - Каждый игрок начинает с 2 костями и тайно их бросает.
            - Игроки по очереди делают ставки. Ставка состоит из количества и значения (например, "3 четвёрки" означает как минимум 3 кости со значением 4).
            - Каждая новая ставка должна быть выше предыдущей (больше костей или то же количество с более высоким значением).
            - Вместо ставки игрок может крикнуть "Лжец!", чтобы оспорить текущую ставку.
            - При оспаривании все кости раскрываются. Если фактическое количество соответствует или превышает ставку, оспаривающий теряет кость. В противном случае теряет кость сделавший ставку.

            Специальное правило: 6 - джокер и считается за любое значение.

            Игра продолжается, пока у одного из игроков не останется костей. Побеждает игрок, у которого остались кости.
            """,
        )
        # Liar's Dice doesn't use static strategies like other games
        # Payoffs are calculated dynamically based on challenge results
        self._create_game_configs(game.id)

        # Ultimatum Game
        game = self.game_factory.create(name=GamesEnum.ULTIMATUM)
        self.translation_factory.create(
            game_id=game.id,
            language="en",
            title="Ultimatum Game",
            description="""
            The Ultimatum Game is a classic experiment in behavioral economics. Two players must decide how to divide a sum of money.

            The game proceeds as follows:
            - Player 1 (Proposer) receives a sum of money and proposes how to split it with Player 2.
            - Player 2 (Responder) can either Accept or Reject the proposal.
            - If accepted, both players receive their proposed shares.
            - If rejected, both players receive nothing.

            The rational choice for the Responder is to accept any non-zero offer, but experiments show people often reject offers they perceive as unfair.

            This game demonstrates the tension between rational self-interest and fairness norms in human decision-making.
            """,
        )
        self.translation_factory.create(
            game_id=game.id,
            language="ru",
            title="Ультиматум",
            description="""
            Игра «Ультиматум» — классический эксперимент в поведенческой экономике. Два игрока должны решить, как разделить сумму денег.

            Игра проходит следующим образом:
            - Игрок 1 (Предлагающий) получает сумму денег и предлагает, как её разделить с Игроком 2.
            - Игрок 2 (Отвечающий) может либо Принять, либо Отклонить предложение.
            - Если предложение принято, оба игрока получают свои доли.
            - Если отклонено, оба игрока не получают ничего.

            Рациональный выбор для Отвечающего — принять любое ненулевое предложение, но эксперименты показывают, что люди часто отклоняют предложения, которые считают несправедливыми.

            Эта игра демонстрирует противоречие между рациональным эгоизмом и нормами справедливости в принятии решений человеком.
            """,
        )
        # Ultimatum doesn't use static strategies like other games
        # Payoffs are calculated dynamically based on proposal and response
        self._create_game_configs(game.id)

    def _create_prisoner_strategies(self, game_id: uuid.UUID) -> None:
        self.game_strategy_factory.create(
            game_id=game_id,
            playerA_strategy=StrategyEnum.COOPERATE,
            playerB_strategy=StrategyEnum.COOPERATE,
            playerA_payoff=3,
            playerB_payoff=3,
        )

        self.game_strategy_factory.create(
            game_id=game_id,
            playerA_strategy=StrategyEnum.COOPERATE,
            playerB_strategy=StrategyEnum.DEFECT,
            playerA_payoff=0,
            playerB_payoff=5,
        )

        self.game_strategy_factory.create(
            game_id=game_id,
            playerA_strategy=StrategyEnum.DEFECT,
            playerB_strategy=StrategyEnum.COOPERATE,
            playerA_payoff=5,
            playerB_payoff=0,
        )

        self.game_strategy_factory.create(
            game_id=game_id,
            playerA_strategy=StrategyEnum.DEFECT,
            playerB_strategy=StrategyEnum.DEFECT,
            playerA_payoff=1,
            playerB_payoff=1,
        )

    def _create_bos_strategies(self, game_id: uuid.UUID) -> None:
        self.game_strategy_factory.create(
            game_id=game_id,
            playerA_strategy=StrategyEnum.COOPERATE,
            playerB_strategy=StrategyEnum.COOPERATE,
            playerA_payoff=3,
            playerB_payoff=2,
        )

        self.game_strategy_factory.create(
            game_id=game_id,
            playerA_strategy=StrategyEnum.COOPERATE,
            playerB_strategy=StrategyEnum.DEFECT,
            playerA_payoff=0,
            playerB_payoff=0,
        )

        self.game_strategy_factory.create(
            game_id=game_id,
            playerA_strategy=StrategyEnum.DEFECT,
            playerB_strategy=StrategyEnum.COOPERATE,
            playerA_payoff=0,
            playerB_payoff=0,
        )

        self.game_strategy_factory.create(
            game_id=game_id,
            playerA_strategy=StrategyEnum.DEFECT,
            playerB_strategy=StrategyEnum.DEFECT,
            playerA_payoff=2,
            playerB_payoff=3,
        )

    def _create_game_configs(self, game_id: uuid.UUID) -> None:
        from app.infrastructure.config import settings

        for _ in range(3):
            game_config = self.game_config_factory.create(
                game_id=game_id,
                opponent_type=settings.OPPONENT_TYPE,
            )
            emotions = self._get_emotions_from_static()

            if emotions:
                self.game_config_emotion_factory.create_from(
                    emotions=emotions,
                    game_config_id=game_config.id,
                )
            else:
                self.game_config_emotion_factory.create_batch(
                    size=3, game_config_id=game_config.id
                )

    def _get_emotions_from_static(self) -> list[dict[str, str]]:
        """Generate emotions from video folder files only"""
        emotions = set()
        static_path = os.path.join(
            os.path.abspath(os.path.dirname(__file__)), "..", "static"
        )

        video_path = os.path.join(static_path, "video")
        if not os.path.exists(video_path):
            return []

        for emotion in os.listdir(video_path):
            emotion_path = os.path.join(video_path, emotion)
            if os.path.isdir(emotion_path):
                emotions.add(emotion)

        emotions_list = list(emotions)
        random.shuffle(emotions_list)
        if len(emotions_list) % 2 != 0:
            emotions_list.pop()

        emotion_pairs = [
            {"emotion_a": emotions_list[i], "emotion_b": emotions_list[i + 1]}
            for i in range(0, len(emotions_list), 2)
        ]

        return emotion_pairs
