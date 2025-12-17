import { Component, ViewChild } from '@angular/core';
import { RouterOutlet, RouterModule } from '@angular/router';
import { MatToolbarModule } from '@angular/material/toolbar';
import { MatButtonModule } from '@angular/material/button';
import { MatIconModule } from '@angular/material/icon';
import { MatSidenavModule, MatSidenav } from '@angular/material/sidenav';
import { MatListModule } from '@angular/material/list';
import { MatTooltipModule } from '@angular/material/tooltip';
import { AuthService } from './core/services/auth.service';
import { CommonModule } from '@angular/common';

@Component({
  selector: 'app-root',
  standalone: true,
  imports: [
    CommonModule,
    RouterOutlet,
    RouterModule,
    MatToolbarModule,
    MatButtonModule,
    MatIconModule,
    MatSidenavModule,
    MatListModule,
    MatTooltipModule
  ],
  template: `
    <mat-toolbar color="primary" class="main-toolbar">
      <button mat-icon-button *ngIf="authService.isAuthenticated()" (click)="drawer.toggle()" class="menu-button">
        <mat-icon>menu</mat-icon>
      </button>
      
      <div class="logo-section">
        <mat-icon class="logo-icon">verified</mat-icon>
        <span class="app-title">ZapSign</span>
      </div>
      
      <span class="spacer"></span>
      
      <div class="nav-buttons" *ngIf="authService.isAuthenticated()">
        <button mat-button routerLink="/dashboard" routerLinkActive="active" class="nav-btn">
          <mat-icon>dashboard</mat-icon>
          <span>Dashboard</span>
        </button>
        <button mat-button routerLink="/documents" routerLinkActive="active" class="nav-btn">
          <mat-icon>description</mat-icon>
          <span>Documentos</span>
        </button>
        <button mat-button routerLink="/companies" routerLinkActive="active" class="nav-btn">
          <mat-icon>business</mat-icon>
          <span>Empresas</span>
        </button>
      </div>
      
      <button mat-icon-button *ngIf="authService.isAuthenticated()" (click)="logout()" class="logout-button" matTooltip="Sair">
        <mat-icon>logout</mat-icon>
      </button>
    </mat-toolbar>

    <mat-sidenav-container class="sidenav-container" *ngIf="authService.isAuthenticated()">
      <mat-sidenav #drawer class="sidenav" fixedInViewport
          [attr.role]="'navigation'"
          [mode]="'over'"
          [opened]="false">
        <mat-toolbar>Menu</mat-toolbar>
        <mat-nav-list>
          <a mat-list-item routerLink="/dashboard" routerLinkActive="active" (click)="drawer.close()">
            <mat-icon matListItemIcon>dashboard</mat-icon>
            <span matListItemTitle>Dashboard</span>
          </a>
          <a mat-list-item routerLink="/documents" routerLinkActive="active" (click)="drawer.close()">
            <mat-icon matListItemIcon>description</mat-icon>
            <span matListItemTitle>Documentos</span>
          </a>
          <a mat-list-item routerLink="/companies" routerLinkActive="active" (click)="drawer.close()">
            <mat-icon matListItemIcon>business</mat-icon>
            <span matListItemTitle>Empresas</span>
          </a>
          <a mat-list-item routerLink="/signers" routerLinkActive="active" (click)="drawer.close()">
            <mat-icon matListItemIcon>person</mat-icon>
            <span matListItemTitle>Signatários</span>
          </a>
        </mat-nav-list>
      </mat-sidenav>
      <mat-sidenav-content>
        <main class="main-content">
          <router-outlet></router-outlet>
        </main>
      </mat-sidenav-content>
    </mat-sidenav-container>

    <div *ngIf="!authService.isAuthenticated()" class="login-container">
      <router-outlet></router-outlet>
    </div>
  `,
  styles: [`
    .main-toolbar {
      box-shadow: 0 2px 8px rgba(0, 0, 0, 0.15);
      z-index: 1000;
      background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    }

    .logo-section {
      display: flex;
      align-items: center;
      gap: 8px;
      font-weight: 500;
    }

    .logo-icon {
      font-size: 28px;
      width: 28px;
      height: 28px;
    }

    .app-title {
      font-size: 20px;
      font-weight: 600;
      letter-spacing: 0.5px;
    }

    .menu-button, .logout-button {
      transition: transform 0.2s, background-color 0.2s;
    }

    .menu-button:hover, .logout-button:hover {
      transform: scale(1.1);
      background-color: rgba(255, 255, 255, 0.1);
    }

    .spacer {
      flex: 1 1 auto;
    }
    
    .nav-buttons {
      display: flex;
      gap: 4px;
      margin-right: 16px;
    }
    
    .nav-btn {
      display: flex;
      align-items: center;
      gap: 6px;
      padding: 0 16px;
      border-radius: 8px;
      transition: all 0.3s ease;
      position: relative;
      overflow: hidden;
    }

    .nav-btn::before {
      content: '';
      position: absolute;
      bottom: 0;
      left: 0;
      width: 100%;
      height: 3px;
      background: white;
      transform: scaleX(0);
      transition: transform 0.3s ease;
    }

    .nav-btn:hover::before {
      transform: scaleX(1);
    }

    .nav-btn:hover {
      background-color: rgba(255, 255, 255, 0.15);
    }
    
    .nav-btn.active {
      background-color: rgba(255, 255, 255, 0.2);
      font-weight: 500;
    }

    .nav-btn.active::before {
      transform: scaleX(1);
    }
    
    .nav-btn mat-icon {
      font-size: 20px;
      width: 20px;
      height: 20px;
    }
    
    @media (max-width: 768px) {
      .nav-buttons span {
        display: none;
      }
      
      .nav-buttons {
        gap: 0;
      }

      .app-title {
        font-size: 16px;
      }

      .logo-icon {
        font-size: 24px;
        width: 24px;
        height: 24px;
      }
    }
    
    .sidenav-container {
      height: calc(100vh - 64px);
      background: #f5f7fa;
    }
    
    .sidenav {
      width: 260px;
      box-shadow: 4px 0 12px rgba(0, 0, 0, 0.1);
      background: linear-gradient(180deg, #ffffff 0%, #f8f9fa 100%);
    }

    .sidenav mat-toolbar {
      background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
      color: white;
      font-weight: 500;
      box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
    }

    .sidenav mat-nav-list a {
      margin: 8px 12px;
      border-radius: 8px;
      transition: all 0.3s ease;
      position: relative;
      overflow: hidden;
    }

    .sidenav mat-nav-list a::before {
      content: '';
      position: absolute;
      left: 0;
      top: 0;
      height: 100%;
      width: 4px;
      background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
      transform: scaleY(0);
      transition: transform 0.3s ease;
    }

    .sidenav mat-nav-list a:hover {
      background-color: rgba(102, 126, 234, 0.1);
    }

    .sidenav mat-nav-list a:hover::before {
      transform: scaleY(1);
    }

    .sidenav mat-nav-list a.active {
      background-color: rgba(102, 126, 234, 0.15);
      font-weight: 500;
    }

    .sidenav mat-nav-list a.active::before {
      transform: scaleY(1);
    }
    
    .main-content {
      padding: 24px;
      min-height: calc(100vh - 64px);
      background: #f5f7fa;
    }
    
    .login-container {
      height: calc(100vh - 64px);
      display: flex;
      align-items: center;
      justify-content: center;
      background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    }

    @media (max-width: 960px) {
      .main-content {
        padding: 16px;
      }
    }
  `]
})
export class AppComponent {
  @ViewChild('drawer') drawer!: MatSidenav;

  constructor(public authService: AuthService) {}

  logout() {
    this.authService.logout();
  }
}
