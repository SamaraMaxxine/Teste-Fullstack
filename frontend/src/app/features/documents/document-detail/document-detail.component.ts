import { Component, OnInit } from '@angular/core';
import { CommonModule } from '@angular/common';
import { ActivatedRoute, Router } from '@angular/router';
import { MatCardModule } from '@angular/material/card';
import { MatButtonModule } from '@angular/material/button';
import { MatIconModule } from '@angular/material/icon';
import { MatProgressSpinnerModule } from '@angular/material/progress-spinner';
import { MatSnackBarModule, MatSnackBar } from '@angular/material/snack-bar';
import { MatTabsModule } from '@angular/material/tabs';
import { MatChipsModule } from '@angular/material/chips';
import { DocumentsService } from '../documents.service';

export interface DocumentDetail {
  id: number;
  name: string;
  status: string;
  company: string;
  pdf_url?: string;
  open_id?: string;
  token?: string;
  created_at: string;
  analysis_summary?: string;
  analysis_missing_topics?: string[];
  analysis_insights?: string[];
  analysis_completed_at?: string;
  signers: any[];
}

@Component({
  selector: 'app-document-detail',
  standalone: true,
  imports: [
    CommonModule,
    MatCardModule,
    MatButtonModule,
    MatIconModule,
    MatProgressSpinnerModule,
    MatSnackBarModule,
    MatTabsModule,
    MatChipsModule
  ],
  template: `
    <div class="container">
      <div class="flex justify-between align-center mb-20">
        <h1>Detalhes do Documento</h1>
        <button mat-button (click)="goBack()">
          <mat-icon>arrow_back</mat-icon>
          Voltar
        </button>
      </div>

      <div *ngIf="loading" class="text-center">
        <mat-spinner></mat-spinner>
        <p>Carregando documento...</p>
      </div>

      <div *ngIf="!loading && document">
        <mat-card class="mb-20">
          <mat-card-header>
            <mat-card-title>{{ document.name }}</mat-card-title>
            <mat-card-subtitle>
              <span class="status-badge" [ngClass]="getStatusClass(document.status)">
                {{ document.status }}
              </span>
            </mat-card-subtitle>
          </mat-card-header>
          <mat-card-content>
            <div class="document-info">
              <p><strong>Empresa:</strong> {{ document.company }}</p>
              <p><strong>Criado em:</strong> {{ document.created_at | date:'dd/MM/yyyy HH:mm' }}</p>
              <p *ngIf="document.open_id"><strong>ID ZapSign:</strong> {{ document.open_id }}</p>
              <p *ngIf="document.pdf_url"><strong>PDF:</strong> 
                <a [href]="document.pdf_url" target="_blank" mat-button color="primary">
                  <mat-icon>open_in_new</mat-icon>
                  Abrir PDF
                </a>
              </p>
            </div>
          </mat-card-content>
          <mat-card-actions>
            <button mat-raised-button color="primary" (click)="reanalyzeDocument()" [disabled]="analyzing">
              <mat-spinner diameter="20" *ngIf="analyzing"></mat-spinner>
              <mat-icon *ngIf="!analyzing">refresh</mat-icon>
              <span *ngIf="!analyzing">Reanalisar</span>
            </button>
          </mat-card-actions>
        </mat-card>

        <mat-card>
          <mat-tab-group>
            <mat-tab label="Signatários">
              <div class="tab-content">
                <div *ngIf="document.signers.length === 0" class="text-center">
                  <mat-icon class="large-icon">person</mat-icon>
                  <p>Nenhum signatário encontrado</p>
                </div>
                <div *ngIf="document.signers.length > 0">
                  <div *ngFor="let signer of document.signers" class="signer-item">
                    <div class="flex justify-between align-center">
                      <div>
                        <h4>{{ signer.name }}</h4>
                        <p>{{ signer.email }}</p>
                      </div>
                      <span class="status-badge" [ngClass]="getStatusClass(signer.status)">
                        {{ signer.status }}
                      </span>
                    </div>
                  </div>
                </div>
              </div>
            </mat-tab>

            <mat-tab label="Análise de IA">
              <div class="tab-content">
                <div *ngIf="!document.analysis_summary" class="text-center">
                  <mat-icon class="large-icon">psychology</mat-icon>
                  <p>Análise não disponível</p>
                  <button mat-raised-button color="primary" (click)="reanalyzeDocument()">
                    <mat-icon>refresh</mat-icon>
                    Iniciar Análise
                  </button>
                </div>
                <div *ngIf="document.analysis_summary">
                  <div class="analysis-section">
                    <h3>Resumo</h3>
                    <p>{{ document.analysis_summary }}</p>
                  </div>

                  <div class="analysis-section" *ngIf="document.analysis_missing_topics?.length">
                    <h3>Tópicos Faltantes</h3>
                    <div class="chips-container">
                      <mat-chip *ngFor="let topic of document.analysis_missing_topics">
                        {{ topic }}
                      </mat-chip>
                    </div>
                  </div>

                  <div class="analysis-section" *ngIf="document.analysis_insights?.length">
                    <h3>Insights</h3>
                    <div class="chips-container">
                      <mat-chip *ngFor="let insight of document.analysis_insights">
                        {{ insight }}
                      </mat-chip>
                    </div>
                  </div>

                  <div *ngIf="document.analysis_completed_at" class="analysis-meta">
                    <p><em>Análise realizada em: {{ document.analysis_completed_at | date:'dd/MM/yyyy HH:mm' }}</em></p>
                  </div>
                </div>
              </div>
            </mat-tab>
          </mat-tab-group>
        </mat-card>
      </div>
    </div>
  `,
  styles: [`
    .document-info p {
      margin: 8px 0;
    }
    
    .tab-content {
      padding: 20px;
    }
    
    .signer-item {
      padding: 16px;
      border-bottom: 1px solid #eee;
    }
    
    .signer-item:last-child {
      border-bottom: none;
    }
    
    .analysis-section {
      margin-bottom: 24px;
    }
    
    .analysis-section h3 {
      margin-bottom: 12px;
      color: #1976d2;
    }
    
    .chips-container {
      display: flex;
      flex-wrap: wrap;
      gap: 8px;
    }
    
    .analysis-meta {
      margin-top: 24px;
      padding-top: 16px;
      border-top: 1px solid #eee;
    }
    
    .large-icon {
      font-size: 48px;
      width: 48px;
      height: 48px;
      color: #ccc;
    }
  `]
})
export class DocumentDetailComponent implements OnInit {
  document: DocumentDetail | null = null;
  loading = false;
  analyzing = false;

  constructor(
    private route: ActivatedRoute,
    private router: Router,
    private docsSvc: DocumentsService,
    private snackBar: MatSnackBar
  ) {}

  ngOnInit() {
    this.loadDocument();
  }

  loadDocument() {
    const id = this.route.snapshot.paramMap.get('id');
    if (id) {
      this.loading = true;
      this.docsSvc.get(parseInt(id)).subscribe({
        next: (data: any) => {
          this.document = data;
          this.loading = false;
        },
        error: (error: any) => {
          this.snackBar.open('Falha ao carregar documento', 'Fechar', { duration: 3000 });
          this.loading = false;
          console.error('Error loading document:', error);
        }
      });
    }
  }

  reanalyzeDocument() {
    if (this.document) {
      this.analyzing = true;
      this.docsSvc.reanalisar(this.document.id).subscribe({
        next: () => {
          this.analyzing = false;
          this.snackBar.open('Reanálise iniciada com sucesso', 'Fechar', { duration: 3000 });
          this.loadDocument(); // Recarregar dados
        },
        error: (error: any) => {
          this.analyzing = false;
          this.snackBar.open('Falha ao iniciar reanálise', 'Fechar', { duration: 3000 });
          console.error('Error reanalyzing document:', error);
        }
      });
    }
  }

  goBack() {
    this.router.navigate(['/documents']);
  }

  getStatusClass(status: string): string {
    switch (status.toLowerCase()) {
      case 'created':
        return 'status-created';
      case 'signed':
        return 'status-signed';
      case 'pending':
        return 'status-pending';
      case 'error':
        return 'status-error';
      default:
        return 'status-created';
    }
  }
}
