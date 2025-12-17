import { Component, OnInit } from '@angular/core';
import { CommonModule } from '@angular/common';
import { Router, RouterModule } from '@angular/router';
import { MatCardModule } from '@angular/material/card';
import { MatButtonModule } from '@angular/material/button';
import { MatIconModule } from '@angular/material/icon';
import { MatProgressSpinnerModule } from '@angular/material/progress-spinner';
import { CompaniesService } from '../companies/companies.service';
import { DocumentsService } from '../documents/documents.service';
import { SignersService } from '../signers/signers.service';
import { forkJoin } from 'rxjs';

@Component({
  selector: 'app-dashboard',
  standalone: true,
  imports: [
    CommonModule,
    RouterModule,
    MatCardModule,
    MatButtonModule,
    MatIconModule,
    MatProgressSpinnerModule
  ],
  template: `
    <div class="dashboard-container">
      <div class="welcome-section">
        <h1>Bem-vindo ao ZapSign</h1>
        <p class="subtitle">Gerencie seus documentos e assinaturas digitais</p>
      </div>

      <div *ngIf="loading" class="loading-container">
        <mat-spinner></mat-spinner>
        <p>Carregando dados...</p>
      </div>

      <div *ngIf="!loading">
        <!-- Card Principal - Criar Documento -->
        <div class="main-action-card">
          <mat-card class="create-document-card">
            <mat-card-content>
              <div class="card-header">
                <div class="icon-wrapper">
                  <mat-icon>note_add</mat-icon>
                </div>
                <div class="card-title">
                  <h2>Criar Novo Documento</h2>
                  <p>Comece enviando um documento para assinatura</p>
                </div>
              </div>
              <button mat-raised-button color="accent" routerLink="/documents/create" class="create-btn">
                <mat-icon>add_circle</mat-icon>
                <span>Criar Documento</span>
              </button>
            </mat-card-content>
          </mat-card>
        </div>

        <!-- Estatísticas de Documentos -->
        <div class="stats-section">
          <h2>Seus Documentos</h2>
          <div class="stats-grid">
            <mat-card class="stat-card total-card">
              <mat-card-content>
                <div class="stat-icon">
                  <mat-icon>description</mat-icon>
                </div>
                <div class="stat-info">
                  <div class="stat-number">{{ stats.documents }}</div>
                  <div class="stat-label">Total</div>
                </div>
              </mat-card-content>
            </mat-card>

            <mat-card class="stat-card pending-card" *ngIf="stats.documentsPending > 0">
              <mat-card-content>
                <div class="stat-icon">
                  <mat-icon>pending</mat-icon>
                </div>
                <div class="stat-info">
                  <div class="stat-number">{{ stats.documentsPending }}</div>
                  <div class="stat-label">Pendentes</div>
                </div>
              </mat-card-content>
            </mat-card>

            <mat-card class="stat-card signed-card" *ngIf="stats.documentsSigned > 0">
              <mat-card-content>
                <div class="stat-icon">
                  <mat-icon>check_circle</mat-icon>
                </div>
                <div class="stat-info">
                  <div class="stat-number">{{ stats.documentsSigned }}</div>
                  <div class="stat-label">Assinados</div>
                </div>
              </mat-card-content>
            </mat-card>
          </div>

          <div class="view-all-section">
            <button mat-raised-button color="primary" routerLink="/documents" class="view-all-btn">
              <mat-icon>folder_open</mat-icon>
              <span>Ver Todos os Documentos</span>
            </button>
          </div>
        </div>

        <!-- Acesso Rápido -->
        <div class="quick-links">
          <h3>Acesso Rápido</h3>
          <div class="links-grid">
            <a routerLink="/companies" class="quick-link">
              <mat-icon>business</mat-icon>
              <span>Empresas</span>
            </a>
            <a routerLink="/signers" class="quick-link">
              <mat-icon>people</mat-icon>
              <span>Signatários</span>
            </a>
          </div>
        </div>
      </div>
    </div>
  `,
  styles: [`
    .dashboard-container {
      padding: 32px;
      max-width: 1200px;
      margin: 0 auto;
      animation: fadeIn 0.4s ease-out;
    }

    @keyframes fadeIn {
      from {
        opacity: 0;
        transform: translateY(20px);
      }
      to {
        opacity: 1;
        transform: translateY(0);
      }
    }

    .welcome-section {
      margin-bottom: 40px;
      text-align: center;
      padding: 32px;
      background: linear-gradient(135deg, rgba(102, 126, 234, 0.1) 0%, rgba(118, 75, 162, 0.1) 100%);
      border-radius: 16px;
    }

    .welcome-section h1 {
      font-size: 36px;
      font-weight: 600;
      margin-bottom: 12px;
      background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
      -webkit-background-clip: text;
      -webkit-text-fill-color: transparent;
      background-clip: text;
    }

    .subtitle {
      font-size: 18px;
      color: #666;
      font-weight: 400;
    }

    .loading-container {
      display: flex;
      flex-direction: column;
      align-items: center;
      justify-content: center;
      padding: 80px 0;
      gap: 20px;
    }

    /* Card de Criar Documento */
    .main-action-card {
      margin-bottom: 48px;
    }

    .create-document-card {
      background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
      color: white;
      border-radius: 20px !important;
      box-shadow: 0 8px 24px rgba(102, 126, 234, 0.4) !important;
      transition: all 0.3s ease;
    }

    .create-document-card:hover {
      transform: translateY(-4px);
      box-shadow: 0 12px 32px rgba(102, 126, 234, 0.5) !important;
    }

    .card-header {
      display: flex;
      align-items: center;
      gap: 24px;
      margin-bottom: 24px;
    }

    .icon-wrapper {
      width: 80px;
      height: 80px;
      background: rgba(255, 255, 255, 0.2);
      border-radius: 20px;
      display: flex;
      align-items: center;
      justify-content: center;
      backdrop-filter: blur(10px);
    }

    .icon-wrapper mat-icon {
      font-size: 48px;
      width: 48px;
      height: 48px;
      color: white;
    }

    .card-title h2 {
      font-size: 28px;
      font-weight: 600;
      margin: 0 0 8px 0;
      color: white;
    }

    .card-title p {
      font-size: 16px;
      margin: 0;
      color: rgba(255, 255, 255, 0.9);
    }

    .create-btn {
      width: 100%;
      height: 56px;
      font-size: 18px;
      font-weight: 600;
      border-radius: 12px !important;
      background: white !important;
      color: #667eea !important;
      box-shadow: 0 4px 12px rgba(0, 0, 0, 0.2) !important;
    }

    .create-btn:hover {
      transform: translateY(-2px);
      box-shadow: 0 6px 16px rgba(0, 0, 0, 0.3) !important;
    }

    .create-btn mat-icon {
      font-size: 24px;
      width: 24px;
      height: 24px;
    }

    /* Seção de Estatísticas */
    .stats-section {
      margin-bottom: 48px;
    }

    .stats-section h2 {
      font-size: 24px;
      font-weight: 600;
      margin-bottom: 24px;
      color: #333;
    }

    .stats-grid {
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
      gap: 24px;
      margin-bottom: 32px;
    }

    .stat-card {
      border-radius: 16px !important;
      box-shadow: 0 4px 12px rgba(0, 0, 0, 0.08) !important;
      transition: all 0.3s ease;
      overflow: hidden;
    }

    .stat-card:hover {
      transform: translateY(-4px);
      box-shadow: 0 8px 20px rgba(0, 0, 0, 0.12) !important;
    }

    .stat-card mat-card-content {
      display: flex;
      align-items: center;
      gap: 20px;
      padding: 24px !important;
    }

    .stat-icon {
      width: 64px;
      height: 64px;
      border-radius: 16px;
      display: flex;
      align-items: center;
      justify-content: center;
      flex-shrink: 0;
    }

    .stat-icon mat-icon {
      font-size: 32px;
      width: 32px;
      height: 32px;
      color: white;
    }

    .total-card .stat-icon {
      background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    }

    .pending-card .stat-icon {
      background: linear-gradient(135deg, #ff9800 0%, #f57c00 100%);
    }

    .signed-card .stat-icon {
      background: linear-gradient(135deg, #4caf50 0%, #2e7d32 100%);
    }

    .stat-info {
      flex: 1;
    }

    .stat-number {
      font-size: 48px;
      font-weight: 700;
      line-height: 1;
      margin-bottom: 8px;
    }

    .total-card .stat-number {
      background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
      -webkit-background-clip: text;
      -webkit-text-fill-color: transparent;
      background-clip: text;
    }

    .pending-card .stat-number {
      color: #f57c00;
    }

    .signed-card .stat-number {
      color: #2e7d32;
    }

    .stat-label {
      font-size: 14px;
      color: #666;
      font-weight: 500;
      text-transform: uppercase;
      letter-spacing: 0.5px;
    }

    .view-all-section {
      text-align: center;
    }

    .view-all-btn {
      height: 48px;
      padding: 0 32px;
      font-size: 16px;
      font-weight: 500;
      border-radius: 12px !important;
    }

    .view-all-btn mat-icon {
      margin-right: 8px;
    }

    /* Acesso Rápido */
    .quick-links {
      background: #f8f9fa;
      padding: 32px;
      border-radius: 16px;
    }

    .quick-links h3 {
      font-size: 20px;
      font-weight: 600;
      margin-bottom: 20px;
      color: #333;
    }

    .links-grid {
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
      gap: 16px;
    }

    .quick-link {
      display: flex;
      flex-direction: column;
      align-items: center;
      gap: 12px;
      padding: 24px;
      background: white;
      border-radius: 12px;
      text-decoration: none;
      color: #333;
      transition: all 0.3s ease;
      box-shadow: 0 2px 8px rgba(0, 0, 0, 0.08);
    }

    .quick-link:hover {
      transform: translateY(-4px);
      box-shadow: 0 6px 16px rgba(0, 0, 0, 0.12);
      color: #667eea;
    }

    .quick-link mat-icon {
      font-size: 36px;
      width: 36px;
      height: 36px;
    }

    .quick-link span {
      font-size: 14px;
      font-weight: 500;
    }

    @media (max-width: 768px) {
      .dashboard-container {
        padding: 16px;
      }

      .welcome-section h1 {
        font-size: 28px;
      }

      .card-header {
        flex-direction: column;
        text-align: center;
      }

      .card-title h2 {
        font-size: 24px;
      }

      .stats-grid {
        grid-template-columns: 1fr;
      }

      .stat-card mat-card-content {
        flex-direction: column;
        text-align: center;
      }
    }
  `]
})
export class DashboardComponent implements OnInit {
  loading = true;
  stats = {
    companies: 0,
    companiesWithToken: 0,
    documents: 0,
    documentsPending: 0,
    documentsSigned: 0,
    signers: 0,
    signersSigned: 0
  };

  constructor(
    private companiesSvc: CompaniesService,
    private documentsSvc: DocumentsService,
    private signersSvc: SignersService,
    private router: Router
  ) {}

  ngOnInit() {
    this.loadStats();
  }

  loadStats() {
    this.loading = true;

    forkJoin({
      companies: this.companiesSvc.list(),
      documents: this.documentsSvc.list(),
      signers: this.signersSvc.list()
    }).subscribe({
      next: (data: any) => {
        // Processar empresas
        const companies = data.companies.results || data.companies;
        this.stats.companies = companies.length;
        this.stats.companiesWithToken = companies.filter((c: any) => c.api_token).length;

        // Processar documentos
        const documents = data.documents.results || data.documents;
        this.stats.documents = documents.length;
        this.stats.documentsPending = documents.filter((d: any) => 
          d.status === 'pending' || d.status === 'created'
        ).length;
        this.stats.documentsSigned = documents.filter((d: any) => 
          d.status === 'signed' || d.status === 'completed'
        ).length;

        // Processar signatários
        const signers = data.signers.results || data.signers;
        this.stats.signers = signers.length;
        this.stats.signersSigned = signers.filter((s: any) => 
          s.status === 'signed'
        ).length;

        this.loading = false;
      },
      error: (error: any) => {
        console.error('Error loading stats:', error);
        this.loading = false;
      }
    });
  }
}
