using AutoMapper;
using Microsoft.Extensions.DependencyInjection;
using UnihockeyStats.Core.Application.Interfaces;
using UnihockeyStats.Core.Application.Mappings;
using UnihockeyStats.Core.Application.Services;

namespace UnihockeyStats.Core.Application;

public static class DependencyInjection
{
    public static IServiceCollection AddApplication(this IServiceCollection services)
    {
        // AutoMapper
        services.AddAutoMapper(typeof(MappingProfile));

        // Services
        services.AddScoped<IPlayerService, PlayerService>();
        services.AddScoped<IGameService, GameService>();
        services.AddScoped<IEventService, EventService>();
        services.AddScoped<IStatisticsService, StatisticsService>();

        return services;
    }
}

