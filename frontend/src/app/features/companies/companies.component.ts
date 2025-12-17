import { Component, OnInit } from '@angular/core';
import { CommonModule } from '@angular/common';
import { MatCardModule } from '@angular/material/card';
import { MatButtonModule } from '@angular/material/button';
import { MatIconModule } from '@angular/material/icon';
import { MatTableModule } from '@angular/material/table';
import { MatProgressSpinnerModule } from '@angular/material/progress-spinner';
import { MatSnackBarModule, MatSnackBar } from '@angular/material/snack-bar';
import { MatDialogModule, MatDialog } from '@angular/material/dialog';
import { MatTooltipModule } from '@angular/material/tooltip';
import { CompaniesDialogComponent } from './companies-dialog.component';
import { CompaniesService, Company } from './companies.service';

@Component({
  selector: 'app-companies',
  standalone: true,
  imports: [
    CommonModule,
    MatCardModule,
    MatButtonModule,
    MatIconModule,
    MatTableModule,
    MatProgressSpinnerModule,
    MatSnackBarModule,
    MatDialogModule,
    MatTooltipModule
  ],
  template: `
    <div class="container">
      <div class="flex justify-between align-center mb-20">
        <h1>Empresas</h1>
        <button mat-raised-button color="primary" (click)="createCompany()">
          <mat-icon>add</mat-icon>
          Nova Empresa
        </button>
      </div>

      <mat-card>
        <mat-card-content>
          <div *ngIf="loading" class="text-center">
            <mat-spinner></mat-spinner>
            <p>Carregando empresas...</p>
          </div>

          <div *ngIf="!loading && companies.length === 0" class="text-center">
            <mat-icon class="large-icon">business</mat-icon>
            <h3>Nenhuma empresa encontrada</h3>
            <p>Crie sua primeira empresa para começar</p>
            <button mat-raised-button color="primary" (click)="createCompany()">
              <mat-icon>add</mat-icon>
              Criar Empresa
            </button>
          </div>

          <div *ngIf="!loading && companies.length > 0">
            <table mat-table [dataSource]="companies" class="full-width">
              <ng-container matColumnDef="name">
                <th mat-header-cell *matHeaderCellDef>Nome</th>
                <td mat-cell *matCellDef="let company">{{ company.name }}</td>
              </ng-container>

              <ng-container matColumnDef="api_token">
                <th mat-header-cell *matHeaderCellDef>Token API</th>
                <td mat-cell *matCellDef="let company">
                  <span *ngIf="company.api_token" class="status-badge status-signed">
                    Configurado
                  </span>
                  <span *ngIf="!company.api_token" class="status-badge status-pending">
                    Não configurado
                  </span>
                </td>
              </ng-container>

              <ng-container matColumnDef="created_at">
                <th mat-header-cell *matHeaderCellDef>Criado em</th>
                <td mat-cell *matCellDef="let company">
                  {{ company.created_at | date:'dd/MM/yyyy HH:mm' }}
                </td>
              </ng-container>

              <ng-container matColumnDef="actions">
                <th mat-header-cell *matHeaderCellDef>Ações</th>
                <td mat-cell *matCellDef="let company">
                  <button mat-icon-button (click)="editCompany(company)" matTooltip="Editar">
                    <mat-icon>edit</mat-icon>
                  </button>
                  <button mat-icon-button (click)="deleteCompany(company.id)" matTooltip="Excluir" color="warn">
                    <mat-icon>delete</mat-icon>
                  </button>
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
export class CompaniesComponent implements OnInit {
  companies: Company[] = [];
  loading = false;
  displayedColumns: string[] = ['name', 'api_token', 'created_at', 'actions'];

  constructor(
    private companiesSvc: CompaniesService,
    private snackBar: MatSnackBar,
    private dialog: MatDialog
  ) {}

  ngOnInit() {
    this.refresh();
  }

  refresh() {
    this.loading = true;
    this.companiesSvc.list().subscribe({
      next: (data: any) => { 
        this.companies = data.results || data; 
        this.loading = false; 
      },
      error: (error) => { 
        this.snackBar.open('Falha ao carregar empresas', 'Fechar', { duration: 3000 });
        this.loading = false; 
        console.error('Error loading companies:', error);
      }
    });
  }

  createCompany() {
    const dialogRef = this.dialog.open(CompaniesDialogComponent, {
      width: '420px',
      data: null,
      disableClose: true
    });

    dialogRef.afterClosed().subscribe((result) => {
      if (!result) return;
      this.companiesSvc.create(result).subscribe({
        next: () => {
          this.snackBar.open('Empresa criada com sucesso', 'Fechar', { duration: 3000 });
          this.refresh();
        },
        error: (error) => {
          this.snackBar.open('Falha ao criar empresa', 'Fechar', { duration: 3000 });
          console.error('Error creating company:', error);
        }
      });
    });
  }

  editCompany(company: Company) {
    const dialogRef = this.dialog.open(CompaniesDialogComponent, {
      width: '420px',
      data: company,
      disableClose: true
    });

    dialogRef.afterClosed().subscribe((result) => {
      if (!result) return;
      this.companiesSvc.update(company.id, result).subscribe({
        next: () => {
          this.snackBar.open('Empresa atualizada com sucesso', 'Fechar', { duration: 3000 });
          this.refresh();
        },
        error: (error) => {
          this.snackBar.open('Falha ao atualizar empresa', 'Fechar', { duration: 3000 });
          console.error('Error updating company:', error);
        }
      });
    });
  }

  deleteCompany(id: number) {
    if (confirm('Tem certeza que deseja excluir esta empresa?')) {
      this.companiesSvc.delete(id).subscribe({
        next: () => {
          this.snackBar.open('Empresa excluída com sucesso', 'Fechar', { duration: 3000 });
          this.refresh();
        },
        error: (error) => {
          this.snackBar.open('Falha ao excluir empresa', 'Fechar', { duration: 3000 });
          console.error('Error deleting company:', error);
        }
      });
    }
  }
}
