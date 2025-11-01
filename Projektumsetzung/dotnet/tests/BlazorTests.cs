using Bunit;
using Microsoft.Extensions.DependencyInjection;
using Xunit;
using UnihockeyStats.BlazorServer.Pages;
using UnihockeyStats.BlazorServer.Services;

namespace UnihockeyStats.Tests.Blazor;

public class LivetickerTests : TestContext
{
    [Fact]
    public void Liveticker_RendersCorrectly()
    {
        // Arrange
        Services.AddSingleton<ApiClient>(new ApiClient(new System.Net.Http.HttpClient()));

        // Act
        var component = RenderComponent<Liveticker>();

        // Assert
        Assert.Contains("Liveticker", component.Markup);
    }
}

public class StatistikTests : TestContext
{
    [Fact]
    public void Statistik_RendersCorrectly()
    {
        // Arrange
        Services.AddSingleton<ApiClient>(new ApiClient(new System.Net.Http.HttpClient()));

        // Act
        var component = RenderComponent<Statistik>();

        // Assert
        Assert.Contains("Statistik", component.Markup);
    }
}

public class ZusammenfassungTests : TestContext
{
    [Fact]
    public void Zusammenfassung_RendersCorrectly()
    {
        // Arrange
        Services.AddSingleton<ApiClient>(new ApiClient(new System.Net.Http.HttpClient()));

        // Act
        var component = RenderComponent<Zusammenfassung>();

        // Assert
        Assert.Contains("Spielzusammenfassung", component.Markup);
    }
}
