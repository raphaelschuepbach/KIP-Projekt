namespace UnihockeyStats.Domain.Enums;

public enum PlayerRole
{
    Goalkeeper,
    FieldPlayer
}

public enum GameStatus
{
    Setup,
    Running,
    Paused,
    Finished
}

public enum EventType
{
    Goal,
    Assist,
    Plus,
    Minus,
    Penalty,
    BullyWon,
    BullyLost,
    PowerplayPlus,
    PowerplayMinus,
    BoxplayPlus,
    BoxplayMinus,
    LinePlus,
    LineMinus
}

public enum Period
{
    First,
    Second,
    Third,
    Overtime
}

