using AutoMapper;
using UnihockeyStats.Core.Application.DTOs;
using UnihockeyStats.Domain.Entities;

namespace UnihockeyStats.Core.Application.Mappings;

public class MappingProfile : Profile
{
    public MappingProfile()
    {
        // Player mappings
        CreateMap<Player, PlayerDto>();
        CreateMap<CreatePlayerDto, Player>();
        CreateMap<UpdatePlayerDto, Player>();

        // Game mappings
        CreateMap<Game, GameDto>();
        CreateMap<CreateGameDto, Game>();
        CreateMap<GamePlayer, GamePlayerDto>();
        CreateMap<GameTimer, GameTimerDto>();

        // Event mappings
        CreateMap<Event, EventDto>();
        CreateMap<CreateEventDto, Event>();
        CreateMap<UpdateEventDto, Event>();
    }
}

