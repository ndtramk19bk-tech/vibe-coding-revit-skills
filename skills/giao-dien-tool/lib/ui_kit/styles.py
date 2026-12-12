# -*- coding: utf-8 -*-
"""Bộ style WPF dùng chung (một bảng màu, một bộ kích thước) cho mọi cửa sổ tool.

Đặt marker trong <Window.Resources> (hoặc <UserControl.Resources>) rồi mở rộng trước khi Parse:

    WINDOW_XAML = u'''<Window ...>
      <Window.Resources>
        <!--UI_STYLES-->
      </Window.Resources>
      ...'''
    window = XamlReader.Parse(styles.apply(WINDOW_XAML))     # hoặc ui_kit.window.create(...)

Cửa sổ tự định nghĩa style cùng x:Key (hoặc style ngầm định cùng TargetType) thì style đó thắng:
apply() bỏ style cùng tên của bộ này. Không chép style vào từng tool.

Khóa (x:Key):
  Bố cục, chữ   SectionBorder, SectionTitle, Label, Muted, ErrorText, ListFrame
  Nút           PrimaryButton (nút chính), ModernButton (nút phụ), SectionToggle (đầu mục thu gọn)
  Nhập liệu     InputBox, NumberBox, InputArea, InputComboBox, TextCheckBox, TextRadio,
                SegmentRadio (lựa chọn dạng nút), TileRadio (lựa chọn bằng hình)
  Danh sách     ItemList + ItemRow (ListBox), ModernDataGrid + GridColumnHeader + GridCell + GridRow
  Khác          ThinProgress (ProgressBar)
  Ngầm định     ComboBoxItem, TreeViewItem, ToolTip
  Brush         TextBrush, MutedBrush, LineBrush, PrimaryBrush, PrimaryHoverBrush, SoftBrush,
                SoftHoverBrush, SelectedBrush, SectionBrush, SurfaceBrush, FrameBrush, ErrorBrush
"""
import re

from System.Windows.Markup import XamlReader
from System.Windows.Media import ColorConverter, SolidColorBrush

MARKER = u'<!--UI_STYLES-->'

# Bảng màu: một nguồn duy nhất cho code Python. XAML bên dưới dùng đúng các giá trị này.
COLORS = {
    'text': '#172033',            # chữ chính
    'muted': '#667085',           # chữ phụ, trạng thái, đếm
    'line': '#D6D6D6',            # viền ô, viền mục
    'line_strong': '#AAB4C0',     # viền checkbox / radio, viền ô khi rê chuột
    'primary': '#0C1E3F',         # nút chính, ô đang chọn, viền khi focus
    'primary_hover': '#18345F',
    'primary_pressed': '#081529',
    'soft': '#E8EDF3',            # nền nút phụ, combo
    'soft_hover': '#DCE4EE',
    'soft_pressed': '#CFD8E3',
    'selected': '#E7EEF8',        # dòng / mục đang chọn
    'section': '#F2F7FC',         # nền SectionBorder
    'surface': '#FAFAFA',         # mặt nền nội dung cửa sổ
    'panel': '#F4F6F8',           # nền dockable panel
    'frame': '#D3DCE3',           # khung ngoài + thanh tiêu đề
    'frame_border': '#000000',
    'header_text': '#344054',     # chữ tiêu đề, nút đóng
    'header_hover': '#E8ECF1',
    'readonly': '#F4F6F9',
    'grid_line': '#E6E9ED',
    'grid_header': '#F7F8FA',
    'disabled_text': '#98A2B3',
    'tooltip_border': '#D0D5DD',
    'footer_text': '#475467',
    'error': '#B22222',           # Firebrick
    'success': '#1E7B4A',
    'notice_bg': '#C4F9FF',
    'notice_text': '#393A73',
}


def brush(hex_color):
    """SolidColorBrush (đã Freeze) từ '#RRGGBB'."""
    value = SolidColorBrush(ColorConverter.ConvertFromString(hex_color))
    value.Freeze()
    return value


def color(hex_color):
    return ColorConverter.ConvertFromString(hex_color)


RESOURCES = u'''
    <SolidColorBrush x:Key="TextBrush" Color="#172033" />
    <SolidColorBrush x:Key="MutedBrush" Color="#667085" />
    <SolidColorBrush x:Key="LineBrush" Color="#D6D6D6" />
    <SolidColorBrush x:Key="PrimaryBrush" Color="#0C1E3F" />
    <SolidColorBrush x:Key="PrimaryHoverBrush" Color="#18345F" />
    <SolidColorBrush x:Key="SoftBrush" Color="#E8EDF3" />
    <SolidColorBrush x:Key="SoftHoverBrush" Color="#DCE4EE" />
    <SolidColorBrush x:Key="SelectedBrush" Color="#E7EEF8" />
    <SolidColorBrush x:Key="SectionBrush" Color="#F2F7FC" />
    <SolidColorBrush x:Key="SurfaceBrush" Color="#FAFAFA" />
    <SolidColorBrush x:Key="FrameBrush" Color="#D3DCE3" />
    <SolidColorBrush x:Key="ErrorBrush" Color="#B22222" />
    <Style x:Key="SectionBorder" TargetType="Border">
      <Setter Property="Padding" Value="12" />
      <Setter Property="CornerRadius" Value="8" />
      <Setter Property="Background" Value="#F2F7FC" />
      <Setter Property="BorderBrush" Value="#D6D6D6" />
      <Setter Property="BorderThickness" Value="1" />
    </Style>
    <Style x:Key="SectionTitle" TargetType="TextBlock">
      <Setter Property="FontWeight" Value="SemiBold" />
      <Setter Property="FontSize" Value="13" />
      <Setter Property="Foreground" Value="#172033" />
      <Setter Property="Margin" Value="0,0,0,10" />
    </Style>
    <Style x:Key="Label" TargetType="TextBlock">
      <Setter Property="FontSize" Value="12" />
      <Setter Property="Foreground" Value="#172033" />
      <Setter Property="VerticalAlignment" Value="Center" />
    </Style>
    <Style x:Key="Muted" TargetType="TextBlock">
      <Setter Property="FontSize" Value="12" />
      <Setter Property="Foreground" Value="#667085" />
      <Setter Property="VerticalAlignment" Value="Center" />
      <Setter Property="TextWrapping" Value="Wrap" />
    </Style>
    <Style x:Key="ErrorText" TargetType="TextBlock">
      <Setter Property="FontSize" Value="12" />
      <Setter Property="Foreground" Value="#B22222" />
      <Setter Property="TextWrapping" Value="Wrap" />
    </Style>
    <Style x:Key="ListFrame" TargetType="Border">
      <Setter Property="Background" Value="White" />
      <Setter Property="BorderBrush" Value="#D6D6D6" />
      <Setter Property="BorderThickness" Value="1" />
      <Setter Property="CornerRadius" Value="6" />
      <Setter Property="Padding" Value="4" />
    </Style>
    <Style x:Key="ModernButton" TargetType="Button">
      <Setter Property="Foreground" Value="#172033" />
      <Setter Property="Background" Value="#E8EDF3" />
      <Setter Property="BorderBrush" Value="#D6D6D6" />
      <Setter Property="BorderThickness" Value="1" />
      <Setter Property="Padding" Value="12,0" />
      <Setter Property="Height" Value="30" />
      <Setter Property="FontSize" Value="12" />
      <Setter Property="Cursor" Value="Hand" />
      <Setter Property="FocusVisualStyle" Value="{x:Null}" />
      <Setter Property="Template">
        <Setter.Value>
          <ControlTemplate TargetType="Button">
            <Border x:Name="bd" CornerRadius="6" Background="{TemplateBinding Background}"
                    BorderBrush="{TemplateBinding BorderBrush}" BorderThickness="{TemplateBinding BorderThickness}">
              <ContentPresenter Margin="{TemplateBinding Padding}" HorizontalAlignment="Center" VerticalAlignment="Center"
                                RecognizesAccessKey="True" />
            </Border>
            <ControlTemplate.Triggers>
              <Trigger Property="IsMouseOver" Value="True"><Setter TargetName="bd" Property="Background" Value="#DCE4EE" /></Trigger>
              <Trigger Property="IsPressed" Value="True"><Setter TargetName="bd" Property="Background" Value="#CFD8E3" /></Trigger>
              <Trigger Property="IsKeyboardFocused" Value="True"><Setter TargetName="bd" Property="BorderBrush" Value="#0C1E3F" /></Trigger>
              <Trigger Property="IsEnabled" Value="False"><Setter Property="Opacity" Value="0.55" /><Setter Property="Cursor" Value="Arrow" /></Trigger>
            </ControlTemplate.Triggers>
          </ControlTemplate>
        </Setter.Value>
      </Setter>
    </Style>
    <Style x:Key="PrimaryButton" TargetType="Button">
      <Setter Property="Width" Value="140" />
      <Setter Property="Height" Value="36" />
      <Setter Property="FontFamily" Value="Segoe UI" />
      <Setter Property="FontSize" Value="12" />
      <Setter Property="FontWeight" Value="SemiBold" />
      <Setter Property="Foreground" Value="White" />
      <Setter Property="Background" Value="#0C1E3F" />
      <Setter Property="BorderBrush" Value="#0C1E3F" />
      <Setter Property="BorderThickness" Value="1" />
      <Setter Property="Cursor" Value="Hand" />
      <Setter Property="FocusVisualStyle" Value="{x:Null}" />
      <Setter Property="Template">
        <Setter.Value>
          <ControlTemplate TargetType="Button">
            <Border x:Name="bd" CornerRadius="6" Background="{TemplateBinding Background}"
                    BorderBrush="{TemplateBinding BorderBrush}" BorderThickness="{TemplateBinding BorderThickness}">
              <ContentPresenter HorizontalAlignment="Center" VerticalAlignment="Center" RecognizesAccessKey="True" />
            </Border>
            <ControlTemplate.Triggers>
              <Trigger Property="IsMouseOver" Value="True">
                <Setter TargetName="bd" Property="Background" Value="#18345F" />
                <Setter TargetName="bd" Property="BorderBrush" Value="#18345F" />
              </Trigger>
              <Trigger Property="IsPressed" Value="True"><Setter TargetName="bd" Property="Background" Value="#081529" /></Trigger>
              <Trigger Property="IsKeyboardFocused" Value="True"><Setter TargetName="bd" Property="BorderBrush" Value="#7FA6D9" /></Trigger>
              <Trigger Property="IsEnabled" Value="False">
                <Setter Property="Opacity" Value="0.45" />
                <Setter Property="Cursor" Value="Arrow" />
              </Trigger>
            </ControlTemplate.Triggers>
          </ControlTemplate>
        </Setter.Value>
      </Setter>
    </Style>
    <Style x:Key="SectionToggle" TargetType="Button">
      <Setter Property="Cursor" Value="Hand" />
      <Setter Property="HorizontalContentAlignment" Value="Stretch" />
      <Setter Property="FocusVisualStyle" Value="{x:Null}" />
      <Setter Property="Template">
        <Setter.Value>
          <ControlTemplate TargetType="Button">
            <Border Background="Transparent"><ContentPresenter HorizontalAlignment="Stretch" /></Border>
          </ControlTemplate>
        </Setter.Value>
      </Setter>
    </Style>
    <Style x:Key="TextCheckBox" TargetType="CheckBox">
      <Setter Property="Cursor" Value="Hand" />
      <Setter Property="Foreground" Value="#172033" />
      <Setter Property="FontSize" Value="12" />
      <Setter Property="FocusVisualStyle" Value="{x:Null}" />
      <Setter Property="Template">
        <Setter.Value>
          <ControlTemplate TargetType="CheckBox">
            <StackPanel Orientation="Horizontal" Background="Transparent">
              <Grid Width="18" Height="18">
                <Border x:Name="box" CornerRadius="3" Background="White" BorderBrush="#AAB4C0" BorderThickness="1" />
                <Path x:Name="check" Stroke="#0C1E3F" StrokeThickness="2" Data="M 3.5 9 L 7.5 13 L 14.5 5" Visibility="Collapsed" />
                <Border x:Name="mixed" Width="8" Height="2" Background="#0C1E3F" Visibility="Collapsed" />
              </Grid>
              <ContentPresenter Margin="8,0,0,0" VerticalAlignment="Center" RecognizesAccessKey="True" />
            </StackPanel>
            <ControlTemplate.Triggers>
              <Trigger Property="IsChecked" Value="True"><Setter TargetName="check" Property="Visibility" Value="Visible" /></Trigger>
              <Trigger Property="IsChecked" Value="{x:Null}"><Setter TargetName="mixed" Property="Visibility" Value="Visible" /></Trigger>
              <Trigger Property="IsMouseOver" Value="True"><Setter TargetName="box" Property="BorderBrush" Value="#0C1E3F" /></Trigger>
              <Trigger Property="IsKeyboardFocused" Value="True"><Setter TargetName="box" Property="BorderBrush" Value="#0C1E3F" /></Trigger>
              <Trigger Property="IsEnabled" Value="False"><Setter Property="Opacity" Value="0.45" /></Trigger>
            </ControlTemplate.Triggers>
          </ControlTemplate>
        </Setter.Value>
      </Setter>
    </Style>
    <Style x:Key="TextRadio" TargetType="RadioButton">
      <Setter Property="Cursor" Value="Hand" />
      <Setter Property="Foreground" Value="#172033" />
      <Setter Property="FontSize" Value="12" />
      <Setter Property="Margin" Value="0,0,0,6" />
      <Setter Property="FocusVisualStyle" Value="{x:Null}" />
      <Setter Property="Template">
        <Setter.Value>
          <ControlTemplate TargetType="RadioButton">
            <StackPanel Orientation="Horizontal" Background="Transparent">
              <Grid Width="18" Height="18">
                <Ellipse x:Name="ring" Fill="White" Stroke="#AAB4C0" StrokeThickness="1" />
                <Ellipse x:Name="dot" Width="8" Height="8" Fill="#0C1E3F" Visibility="Collapsed" />
              </Grid>
              <ContentPresenter Margin="8,0,0,0" VerticalAlignment="Center" RecognizesAccessKey="True" />
            </StackPanel>
            <ControlTemplate.Triggers>
              <Trigger Property="IsChecked" Value="True"><Setter TargetName="dot" Property="Visibility" Value="Visible" /></Trigger>
              <Trigger Property="IsMouseOver" Value="True"><Setter TargetName="ring" Property="Stroke" Value="#0C1E3F" /></Trigger>
              <Trigger Property="IsKeyboardFocused" Value="True"><Setter TargetName="ring" Property="Stroke" Value="#0C1E3F" /></Trigger>
              <Trigger Property="IsEnabled" Value="False"><Setter Property="Opacity" Value="0.45" /></Trigger>
            </ControlTemplate.Triggers>
          </ControlTemplate>
        </Setter.Value>
      </Setter>
    </Style>
    <Style x:Key="SegmentRadio" TargetType="RadioButton">
      <Setter Property="Foreground" Value="#172033" />
      <Setter Property="Background" Value="#E8EDF3" />
      <Setter Property="FontSize" Value="12" />
      <Setter Property="Height" Value="30" />
      <Setter Property="Padding" Value="12,0" />
      <Setter Property="Cursor" Value="Hand" />
      <Setter Property="FocusVisualStyle" Value="{x:Null}" />
      <Setter Property="Template">
        <Setter.Value>
          <ControlTemplate TargetType="RadioButton">
            <Border x:Name="bd" CornerRadius="6" Background="{TemplateBinding Background}" BorderBrush="#D6D6D6" BorderThickness="1">
              <ContentPresenter Margin="{TemplateBinding Padding}" HorizontalAlignment="Center" VerticalAlignment="Center" />
            </Border>
            <ControlTemplate.Triggers>
              <Trigger Property="IsMouseOver" Value="True"><Setter TargetName="bd" Property="Background" Value="#DCE4EE" /></Trigger>
              <Trigger Property="IsChecked" Value="True">
                <Setter TargetName="bd" Property="Background" Value="#0C1E3F" />
                <Setter TargetName="bd" Property="BorderBrush" Value="#0C1E3F" />
                <Setter Property="Foreground" Value="White" />
              </Trigger>
              <Trigger Property="IsEnabled" Value="False"><Setter Property="Opacity" Value="0.45" /></Trigger>
            </ControlTemplate.Triggers>
          </ControlTemplate>
        </Setter.Value>
      </Setter>
    </Style>
    <Style x:Key="TileRadio" TargetType="RadioButton">
      <Setter Property="Height" Value="58" />
      <Setter Property="Margin" Value="3,0" />
      <Setter Property="Cursor" Value="Hand" />
      <Setter Property="FocusVisualStyle" Value="{x:Null}" />
      <Setter Property="Template">
        <Setter.Value>
          <ControlTemplate TargetType="RadioButton">
            <Border x:Name="bd" CornerRadius="6" Background="White" BorderBrush="#D6D6D6" BorderThickness="1">
              <ContentPresenter HorizontalAlignment="Center" VerticalAlignment="Center" />
            </Border>
            <ControlTemplate.Triggers>
              <Trigger Property="IsMouseOver" Value="True"><Setter TargetName="bd" Property="Background" Value="#F2F7FC" /></Trigger>
              <Trigger Property="IsChecked" Value="True">
                <Setter TargetName="bd" Property="Background" Value="#E7EEF8" />
                <Setter TargetName="bd" Property="BorderBrush" Value="#0C1E3F" />
                <Setter TargetName="bd" Property="BorderThickness" Value="2" />
              </Trigger>
              <Trigger Property="IsEnabled" Value="False"><Setter Property="Opacity" Value="0.45" /></Trigger>
            </ControlTemplate.Triggers>
          </ControlTemplate>
        </Setter.Value>
      </Setter>
    </Style>
    <Style x:Key="InputComboBox" TargetType="ComboBox">
      <Setter Property="Height" Value="30"/><Setter Property="Padding" Value="10,0"/><Setter Property="FontSize" Value="12"/>
      <Setter Property="Foreground" Value="#172033"/><Setter Property="Background" Value="#E8EDF3"/>
      <Setter Property="BorderBrush" Value="#D6D6D6"/><Setter Property="BorderThickness" Value="1"/><Setter Property="Cursor" Value="Hand"/>
      <Setter Property="MaxDropDownHeight" Value="320"/><Setter Property="FocusVisualStyle" Value="{x:Null}"/>
      <Setter Property="HorizontalContentAlignment" Value="Left"/><Setter Property="VerticalContentAlignment" Value="Center"/>
      <Setter Property="Template"><Setter.Value>
        <ControlTemplate TargetType="ComboBox">
          <Grid>
            <Border x:Name="comboBorder" CornerRadius="6" Background="{TemplateBinding Background}" BorderBrush="{TemplateBinding BorderBrush}" BorderThickness="{TemplateBinding BorderThickness}">
              <Grid><Grid.ColumnDefinitions><ColumnDefinition Width="*"/><ColumnDefinition Width="30"/></Grid.ColumnDefinitions>
                <ContentPresenter Grid.Column="0" Margin="{TemplateBinding Padding}" HorizontalAlignment="{TemplateBinding HorizontalContentAlignment}"
                                  VerticalAlignment="{TemplateBinding VerticalContentAlignment}" Content="{TemplateBinding SelectionBoxItem}"
                                  ContentTemplate="{TemplateBinding SelectionBoxItemTemplate}" ContentTemplateSelector="{TemplateBinding ItemTemplateSelector}"
                                  IsHitTestVisible="False"/>
                <Border Grid.Column="1" Background="Transparent"><Path Width="8" Height="5" HorizontalAlignment="Center" VerticalAlignment="Center" Fill="#172033" Stretch="Fill" Data="M 0 0 L 8 0 L 4 5 Z"/></Border>
              </Grid>
            </Border>
            <ToggleButton Background="Transparent" BorderThickness="0" Focusable="False" ClickMode="Press" IsChecked="{Binding IsDropDownOpen, RelativeSource={RelativeSource TemplatedParent}, Mode=TwoWay}">
              <ToggleButton.Template><ControlTemplate TargetType="ToggleButton"><Border Background="Transparent"/></ControlTemplate></ToggleButton.Template>
            </ToggleButton>
            <Popup x:Name="PART_Popup" Placement="Bottom" IsOpen="{TemplateBinding IsDropDownOpen}" AllowsTransparency="True" Focusable="False" PopupAnimation="Fade">
              <Border Margin="0,4,0,0" MinWidth="{Binding ActualWidth, RelativeSource={RelativeSource TemplatedParent}}" MaxHeight="{TemplateBinding MaxDropDownHeight}"
                      Background="White" BorderBrush="#D6D6D6" BorderThickness="1" CornerRadius="6">
                <ScrollViewer Margin="2" SnapsToDevicePixels="True"><StackPanel IsItemsHost="True" KeyboardNavigation.DirectionalNavigation="Contained"/></ScrollViewer>
              </Border>
            </Popup>
          </Grid>
          <ControlTemplate.Triggers>
            <Trigger Property="IsMouseOver" Value="True"><Setter TargetName="comboBorder" Property="Background" Value="#DCE4EE"/></Trigger>
            <Trigger Property="IsKeyboardFocusWithin" Value="True"><Setter TargetName="comboBorder" Property="BorderBrush" Value="#0C1E3F"/></Trigger>
            <Trigger Property="IsDropDownOpen" Value="True"><Setter TargetName="comboBorder" Property="BorderBrush" Value="#0C1E3F"/></Trigger>
            <Trigger Property="IsEnabled" Value="False"><Setter TargetName="comboBorder" Property="Opacity" Value="0.45"/><Setter Property="Cursor" Value="Arrow"/></Trigger>
          </ControlTemplate.Triggers>
        </ControlTemplate>
      </Setter.Value></Setter>
    </Style>
    <Style TargetType="ComboBoxItem">
      <Setter Property="Padding" Value="8,5"/><Setter Property="Margin" Value="1"/><Setter Property="HorizontalContentAlignment" Value="Stretch"/>
      <Setter Property="Foreground" Value="#172033"/>
      <Style.Triggers><Trigger Property="IsHighlighted" Value="True"><Setter Property="Background" Value="#DCE4EE"/></Trigger><Trigger Property="IsSelected" Value="True"><Setter Property="Background" Value="#E7EEF8"/></Trigger></Style.Triggers>
    </Style>
    <Style x:Key="InputBox" TargetType="TextBox">
      <Setter Property="Height" Value="28" />
      <Setter Property="Padding" Value="8,0" />
      <Setter Property="FontSize" Value="12" />
      <Setter Property="Foreground" Value="#172033" />
      <Setter Property="Background" Value="White" />
      <Setter Property="BorderBrush" Value="#D6D6D6" />
      <Setter Property="BorderThickness" Value="1" />
      <Setter Property="VerticalContentAlignment" Value="Center" />
      <Setter Property="FocusVisualStyle" Value="{x:Null}" />
      <Setter Property="Template">
        <Setter.Value>
          <ControlTemplate TargetType="TextBox">
            <Border x:Name="bd" CornerRadius="6" Background="{TemplateBinding Background}"
                    BorderBrush="{TemplateBinding BorderBrush}" BorderThickness="{TemplateBinding BorderThickness}">
              <ScrollViewer x:Name="PART_ContentHost" Margin="{TemplateBinding Padding}" VerticalAlignment="{TemplateBinding VerticalContentAlignment}" />
            </Border>
            <ControlTemplate.Triggers>
              <Trigger Property="IsKeyboardFocused" Value="True"><Setter TargetName="bd" Property="BorderBrush" Value="#0C1E3F" /></Trigger>
              <Trigger Property="IsReadOnly" Value="True"><Setter TargetName="bd" Property="Background" Value="#F4F6F9" /></Trigger>
              <Trigger Property="IsEnabled" Value="False"><Setter Property="Opacity" Value="0.55" /></Trigger>
            </ControlTemplate.Triggers>
          </ControlTemplate>
        </Setter.Value>
      </Setter>
    </Style>
    <Style x:Key="NumberBox" TargetType="TextBox" BasedOn="{StaticResource InputBox}">
      <Setter Property="HorizontalContentAlignment" Value="Right" />
    </Style>
    <Style x:Key="InputArea" TargetType="TextBox" BasedOn="{StaticResource InputBox}">
      <Setter Property="Height" Value="Auto" />
      <Setter Property="MinHeight" Value="60" />
      <Setter Property="Padding" Value="8,6" />
      <Setter Property="AcceptsReturn" Value="True" />
      <Setter Property="TextWrapping" Value="Wrap" />
      <Setter Property="VerticalContentAlignment" Value="Top" />
      <Setter Property="VerticalScrollBarVisibility" Value="Auto" />
    </Style>
    <Style x:Key="ItemList" TargetType="ListBox">
      <Setter Property="BorderThickness" Value="0" />
      <Setter Property="Background" Value="Transparent" />
      <Setter Property="ScrollViewer.HorizontalScrollBarVisibility" Value="Disabled" />
      <Setter Property="ScrollViewer.VerticalScrollBarVisibility" Value="Auto" />
      <Setter Property="VirtualizingPanel.IsVirtualizing" Value="True" />
    </Style>
    <Style x:Key="ItemRow" TargetType="ListBoxItem">
      <Setter Property="Padding" Value="0" />
      <Setter Property="Margin" Value="0,1" />
      <Setter Property="HorizontalContentAlignment" Value="Stretch" />
      <Setter Property="Foreground" Value="#172033" />
      <Setter Property="FocusVisualStyle" Value="{x:Null}" />
      <Setter Property="Template">
        <Setter.Value>
          <ControlTemplate TargetType="ListBoxItem">
            <Border x:Name="rowBorder" CornerRadius="4" Background="Transparent" Padding="6,4">
              <ContentPresenter />
            </Border>
            <ControlTemplate.Triggers>
              <Trigger Property="IsMouseOver" Value="True"><Setter TargetName="rowBorder" Property="Background" Value="#E7EEF8" /></Trigger>
              <Trigger Property="IsSelected" Value="True"><Setter TargetName="rowBorder" Property="Background" Value="#DCE4EE" /></Trigger>
              <Trigger Property="IsEnabled" Value="False"><Setter Property="Opacity" Value="0.55" /></Trigger>
            </ControlTemplate.Triggers>
          </ControlTemplate>
        </Setter.Value>
      </Setter>
    </Style>
    <Style x:Key="ModernDataGrid" TargetType="DataGrid">
      <Setter Property="AutoGenerateColumns" Value="False" />
      <Setter Property="CanUserAddRows" Value="False" />
      <Setter Property="CanUserDeleteRows" Value="False" />
      <Setter Property="CanUserReorderColumns" Value="False" />
      <Setter Property="CanUserResizeColumns" Value="True" />
      <Setter Property="CanUserSortColumns" Value="False" />
      <Setter Property="IsReadOnly" Value="True" />
      <Setter Property="SelectionMode" Value="Extended" />
      <Setter Property="SelectionUnit" Value="FullRow" />
      <Setter Property="HeadersVisibility" Value="Column" />
      <Setter Property="RowHeaderWidth" Value="0" />
      <Setter Property="GridLinesVisibility" Value="Horizontal" />
      <Setter Property="HorizontalGridLinesBrush" Value="#E6E9ED" />
      <Setter Property="RowHeight" Value="30" />
      <Setter Property="ColumnHeaderHeight" Value="32" />
      <Setter Property="BorderThickness" Value="0" />
      <Setter Property="Background" Value="Transparent" />
      <Setter Property="RowBackground" Value="Transparent" />
      <Setter Property="Foreground" Value="#172033" />
      <Setter Property="FontSize" Value="12" />
      <Setter Property="EnableRowVirtualization" Value="True" />
    </Style>
    <Style x:Key="GridColumnHeader" TargetType="DataGridColumnHeader">
      <Setter Property="Background" Value="#F7F8FA" />
      <Setter Property="Foreground" Value="#172033" />
      <Setter Property="FontWeight" Value="SemiBold" />
      <Setter Property="BorderBrush" Value="#D6D6D6" />
      <Setter Property="BorderThickness" Value="0,0,1,1" />
      <Setter Property="Padding" Value="10,0" />
    </Style>
    <Style x:Key="GridCell" TargetType="DataGridCell">
      <Setter Property="Background" Value="Transparent" />
      <Setter Property="BorderThickness" Value="0" />
      <Setter Property="Padding" Value="9,0" />
      <Setter Property="FocusVisualStyle" Value="{x:Null}" />
      <Setter Property="Template">
        <Setter.Value>
          <ControlTemplate TargetType="DataGridCell">
            <Border Background="{TemplateBinding Background}" Padding="{TemplateBinding Padding}">
              <ContentPresenter VerticalAlignment="Center" />
            </Border>
          </ControlTemplate>
        </Setter.Value>
      </Setter>
      <Style.Triggers>
        <Trigger Property="IsSelected" Value="True">
          <Setter Property="Background" Value="#E7EEF8" />
          <Setter Property="Foreground" Value="#172033" />
        </Trigger>
      </Style.Triggers>
    </Style>
    <Style x:Key="GridRow" TargetType="DataGridRow">
      <Setter Property="Foreground" Value="#172033" />
      <Style.Triggers>
        <Trigger Property="IsMouseOver" Value="True"><Setter Property="Background" Value="#F2F7FC" /></Trigger>
        <Trigger Property="IsEnabled" Value="False"><Setter Property="Foreground" Value="#98A2B3" /></Trigger>
      </Style.Triggers>
    </Style>
    <Style x:Key="ThinProgress" TargetType="ProgressBar">
      <Setter Property="Height" Value="8" />
      <Setter Property="Minimum" Value="0" />
      <Setter Property="Maximum" Value="100" />
      <Setter Property="Foreground" Value="#0C1E3F" />
      <Setter Property="Background" Value="#E8EDF3" />
      <Setter Property="Template">
        <Setter.Value>
          <ControlTemplate TargetType="ProgressBar">
            <Grid>
              <Border x:Name="PART_Track" CornerRadius="4" Background="{TemplateBinding Background}" />
              <Border x:Name="PART_Indicator" CornerRadius="4" Background="{TemplateBinding Foreground}" HorizontalAlignment="Left" />
            </Grid>
          </ControlTemplate>
        </Setter.Value>
      </Setter>
    </Style>
    <Style TargetType="TreeViewItem">
      <Setter Property="Padding" Value="3,3" />
      <Setter Property="Foreground" Value="#172033" />
      <Setter Property="FontSize" Value="12" />
    </Style>
    <Style TargetType="ToolTip">
      <Setter Property="FontSize" Value="12" />
      <Setter Property="Foreground" Value="#172033" />
      <Setter Property="Background" Value="White" />
      <Setter Property="BorderBrush" Value="#D0D5DD" />
      <Setter Property="Padding" Value="8,5" />
    </Style>
'''

_BLOCK = re.compile(r'^    (<Style\b.*?^    </Style>\n|<SolidColorBrush\b[^\n]*/>\n)', re.S | re.M)


def _blocks():
    """[(tên, đoạn XAML)]: tên = x:Key, hoặc 'type:<TargetType>' với style ngầm định."""
    blocks = []
    for match in _BLOCK.finditer(RESOURCES):
        text = match.group(1)
        head = text.split('\n', 1)[0]
        key = re.search(r'x:Key="([^"]+)"', head)
        target = re.search(r'TargetType="([^"]+)"', head)
        blocks.append((key.group(1) if key else 'type:' + target.group(1), text))
    return blocks


def keys():
    """Danh sách khóa có trong bộ style (để kiểm tra / tài liệu)."""
    return [name for name, _ in _blocks()]


def apply(xaml):
    """xaml với MARKER được thay bằng các style mà XAML chưa tự định nghĩa."""
    if MARKER not in xaml:
        return xaml
    own = set(re.findall(r'x:Key="([^"]+)"', xaml))
    own.update('type:' + target for target in
               re.findall(r'<Style\s+TargetType="([^"]+)"(?![^>]*x:Key)', xaml))
    text = u''.join(block for name, block in _blocks() if name not in own)
    return xaml.replace(MARKER, text.strip() + u'\n', 1)


_HEADER_BUTTON_XAML = u'''<Style xmlns="http://schemas.microsoft.com/winfx/2006/xaml/presentation"
       xmlns:x="http://schemas.microsoft.com/winfx/2006/xaml" TargetType="Button">
  <Setter Property="Background" Value="Transparent" />
  <Setter Property="BorderThickness" Value="0" />
  <Setter Property="Padding" Value="0" />
  <Setter Property="Cursor" Value="Hand" />
  <Setter Property="FocusVisualStyle" Value="{x:Null}" />
  <Setter Property="Template">
    <Setter.Value>
      <ControlTemplate TargetType="Button">
        <Border x:Name="bd" CornerRadius="6" Background="{TemplateBinding Background}">
          <ContentPresenter HorizontalAlignment="Center" VerticalAlignment="Center" />
        </Border>
        <ControlTemplate.Triggers>
          <Trigger Property="IsMouseOver" Value="True"><Setter TargetName="bd" Property="Background" Value="#E8ECF1" /></Trigger>
          <Trigger Property="IsPressed" Value="True"><Setter TargetName="bd" Property="Background" Value="#DCE4EE" /></Trigger>
        </ControlTemplate.Triggers>
      </ControlTemplate>
    </Setter.Value>
  </Setter>
</Style>'''


def header_button_style():
    """Style nút trên thanh tiêu đề (ⓘ, đóng, nút phụ): nền trong suốt, rê chuột #E8ECF1."""
    return XamlReader.Parse(_HEADER_BUTTON_XAML)
