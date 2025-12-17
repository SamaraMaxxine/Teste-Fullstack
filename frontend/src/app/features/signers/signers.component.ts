import { Component, OnInit } from '@angular/core';
import { CommonModule } from '@angular/common';
import { MatCardModule } from '@angular/material/card';
import { MatButtonModule } from '@angular/material/button';
import { MatIconModule } from '@angular/material/icon';
import { MatTableModule } from '@angular/material/table';
import { MatProgressSpinnerModule } from '@angular/material/progress-spinner';
import { MatSnackBarModule, MatSnackBar } from '@angular/material/snack-bar';
import { SignersService } from './signers.service';

export interface Signer {
  id: number;
  name: string;
  email: string;
  status: string;
  document: string;
  created_at: string;
}

@Component({
  selector: 'app-signers',
  standalone: true,
  imports: [
    CommonModule,
    MatCardModule,
    MatButtonModule,
    MatIconModule,
    MatTableModule,
    MatProgressSpinnerModule,
    MatSnackBarModule
  ],
  template: `
    <div class="container">
      <div class="flex justify-between align-center mb-20">
        <h1>Signatários</h1>
        <button mat-raised-button color="primary" (click)="refresh()">
          <mat-icon>refresh</mat-icon>
          Atualizar
        </button>
      </div>

      <mat-card>
        <mat-card-content>
          <div *ngIf="loading" class="text-center">
            <mat-spinner></mat-spinner>
            <p>Carregando signatários...</p>
          </div>

          <div *ngIf="!loading && signers.length === 0" class="text-center">
            <mat-icon class="large-icon">person</mat-icon>
            <h3>Nenhum signatário encontrado</h3>
            <p>Os signatários aparecerão aqui quando documentos forem criados</p>
          </div>

          <div *ngIf="!loading && signers.length > 0">
            <table mat-table [dataSource]="signers" class="full-width">
              <ng-container matColumnDef="name">
                <th mat-header-cell *matHeaderCellDef>Nome</th>
                <td mat-cell *matCellDef="let signer">{{ signer.name }}</td>
              </ng-container>

              <ng-container matColumnDef="email">
                <th mat-header-cell *matHeaderCellDef>E-mail</th>
                <td mat-cell *matCellDef="let signer">{{ signer.email }}</td>
              </ng-container>

              <ng-container matColumnDef="status">
                <th mat-header-cell *matHeaderCellDef>Status</th>
                <td mat-cell *matCellDef="let signer">
                  <span class="status-badge" [ngClass]="getStatusClass(signer.status)">
                    {{ signer.status }}
                  </span>
                </td>
              </ng-container>

              <ng-container matColumnDef="document">
                <th mat-header-cell *matHeaderCellDef>Documento</th>
                <td mat-cell *matCellDef="let signer">{{ signer.document }}</td>
              </ng-container>

              <ng-container matColumnDef="created_at">
                <th mat-header-cell *matHeaderCellDef>Criado em</th>
                <td mat-cell *matCellDef="let signer">
                  {{ signer.created_at | date:'dd/MM/yyyy HH:mm' }}
                </td>
              </ng-container>

              <tr mat-header-row *matHeaderRowDef="displayedColumns"></tr>
              <tr mat-row *matRowDef="let row; columns: displayedColumns;"></tr>
            </table>
          </div>
        </mat-card-content>
      </mat-card>
    </div>
  `,
  styles: [`
    .large-icon {
      font-size: 48px;
      width: 48px;
      height: 48px;
      color: #ccc;
    }
  `]
})
export class SignersComponent implements OnInit {
  signers: Signer[] = [];
  loading = false;
  displayedColumns: string[] = ['name', 'email', 'status', 'document', 'created_at'];

  constructor(
    private signersSvc: SignersService,
    private snackBar: MatSnackBar
  ) {}

  ngOnInit() {
    this.refresh();
  }

  refresh() {
    this.loading = true;
    this.signersSvc.list().subscribe({
      next: (data: any) => { 
        this.signers = data.results || data; 
        this.loading = false; 
      },
      error: (error) => { 
        this.snackBar.open('Falha ao carregar signatários', 'Fechar', { duration: 3000 });
        this.loading = false; 
        console.error('Error loading signers:', error);
      }
    });
  }

  getStatusClass(status: string): string {
    switch (status.toLowerCase()) {
      case 'signed':
        return 'status-signed';
      case 'pending':
        return 'status-pending';
      case 'error':
        return 'status-error';
      default:
        return 'status-pending';
    }
  }
}
