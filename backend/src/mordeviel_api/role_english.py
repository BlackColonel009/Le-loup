"""English card names, timing, summaries, rules and tips."""
ENGLISH = {
    "villageois": [
        "Villager",
        "Day",
        "Find the wolves through debate and the daily vote.",
        "You have no night action. Listen for changes in each player’s story and use your vote to protect the village.",
        "Ask a suspect what changed their mind before the last vote."
    ],
    "loup-garou": [
        "Werewolf",
        "Night",
        "Agree on one victim with your pack each night.",
        "Every living wolf must confirm the same target before time runs out. A missing vote or disagreement cancels the hunt.",
        "Settle on a target early so everyone can confirm."
    ],
    "voyante": [
        "Seer",
        "Night",
        "Investigate another player each night.",
        "Only you and the Game Master see the result. Normally you learn the exact role. If the game uses team-only readings, check the Codex before play.",
        "Ask a question you already know the answer to."
    ],
    "sorciere": [
        "Witch",
        "Night",
        "Save a life or poison a player. Each potion works once.",
        "After the hunt you may use both potions in one night. While you have the life potion, you can see the main victim and save them, including yourself. Saving them also cancels infection. You cannot revive the dead.",
        "Wait for a second clue before using poison."
    ],
    "chasseur": [
        "Hunter",
        "When you die",
        "When you die, shoot a surviving player.",
        "After a night death, shoot at dawn after deaths are announced. After a council vote, shoot before the next night. Losing your power through the Elder prevents the shot.",
        "Keep a suspect in mind before nightfall."
    ],
    "petite-fille": [
        "Little Girl",
        "While the wolves are awake",
        "Listen for one anonymous pack message per night.",
        "A one-in-three chance of discovery reveals your identity to the wolves alone. If nobody has written yet, you still spend your attempt.",
        "Give the wolves time to talk first."
    ],
    "voleur-metamorphe": [
        "Thief / Shapeshifter",
        "Start of the game",
        "Swap two players’ roles at the start of the first night.",
        "You may include yourself. The swap happens before Cupid acts. Both players learn of the change privately and follow their new cards.",
        "Check your new objective if you traded your own card."
    ],
    "cupidon": [
        "Cupid",
        "First night",
        "Choose two lovers on the first night.",
        "You may choose yourself. Lovers recognize each other privately. When one dies, the other follows. Lovers on opposing teams win together as the last two survivors. Otherwise they keep their team objective.",
        "Think about who might defend each other at council."
    ],
    "salvateur": [
        "Guardian / Protector",
        "Night",
        "Protect one player before the wolves hunt.",
        "You can protect yourself, but never the same player on consecutive nights. Protection blocks the pack and the Alpha’s extra attack. Poison and the White Wolf’s personal attack still work.",
        "Remember whom you protected last night."
    ],
    "ancien": [
        "Elder",
        "Passive protection",
        "Survive the first lethal pack attack.",
        "If a vote, poison or the Hunter kills you directly, players still on the Village team lose their powers. Heartbreak does not trigger this penalty. Solo players and infected players keep their powers.",
        "Ask the council to weigh its evidence before voting."
    ],
    "bouc-emissaire": [
        "Scapegoat",
        "Tied vote",
        "A tie at the top of the vote can cost you your life.",
        "You die instead of the tied targets, even if a blank vote shares the lead. No votes means no sacrifice. After a vote eliminates you, choose who may vote the next day. Passing preserves normal voting rights. Confirming an empty list silences every vote.",
        "Encourage undecided players to break a tie."
    ],
    "grand-mechant-loup": [
        "Big Bad Wolf / Alpha",
        "Night",
        "Hunt with the pack and choose an extra victim.",
        "Your second hunt is available only while no member of the pack has died.",
        "Track pack losses before planning a second attack."
    ],
    "loup-blanc": [
        "White Wolf / Lone Wolf",
        "Night",
        "Join the pack but be the last player alive to win.",
        "On even nights, you may kill another wolf. While you live, the pack cannot win through numbers alone.",
        "Count villagers and wolves separately before betraying the pack."
    ],
    "pere-des-loups": [
        "Father of Wolves",
        "After the pack hunts",
        "Once per game, infect the victim instead of killing them.",
        "If the target survives, they join the pack at the start of the next night. They keep their card and powers but now share the pack’s objective.",
        "Consider infecting someone the council trusts."
    ],
    "idiot-du-village": [
        "Village Fool",
        "Daytime vote",
        "Survive your first condemnation at council.",
        "Your card is revealed and you permanently lose your vote. You may still speak. The pardon does not block other attacks and is lost if the Elder strips the Village of its powers.",
        "Use your remaining influence to challenge weak accusations."
    ],
    "joueur-de-flute": [
        "Pied Piper",
        "Night",
        "Charm up to two other survivors each night.",
        "Choose players who are not yet charmed. Charmed players recognize each other. You win when every other survivor is charmed. Infection changes your objective to the pack’s.",
        "Track who still needs to hear your tune."
    ],
    "ange": [
        "Angel",
        "First village vote",
        "Win by being condemned in the first village vote.",
        "Night deaths and heartbreak do not count. If you survive the first vote without winning, you become a regular Villager.",
        "A small contradiction can attract just enough suspicion."
    ],
    "deux-soeurs": [
        "Two Sisters",
        "First night",
        "Recognize your sister on the first night.",
        "Both cards enter play together. You start as allies, without a permanent private chat. One sister’s death does not kill the other. Infection is not announced to the other sister.",
        "Question different suspects and compare answers at council."
    ],
    "sulfuron-le-fourbe": [
        "Sulfuron · The Trickster",
        "Night",
        "Use a Bluff or set a trap to earn an extra life.",
        "Win alone if you survive with only Village players left. A Bluff announces a false role 90% of the time and never changes the card. Wait two nights between Bluffs. A trap reveals a random survivor’s true card. Earn a life if the pack or the next vote kills that player. Extra lives only protect against pack attacks in Classic mode.",
        "Consider whether the village will act on a public reveal."
    ]
}
