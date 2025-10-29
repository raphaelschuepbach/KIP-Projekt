using UnihockeyStats.MauiApp.Views;

namespace UnihockeyStats.MauiApp;

public partial class App : Application
{
    public App()
    {
        InitializeComponent();

        MainPage = new AppShell();
    }
}
