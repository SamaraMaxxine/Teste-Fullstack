import { Component, OnInit } from '@angular/core';
import { CommonModule } from '@angular/common';
import { MatCardModule } from '@angular/material/card';
import { MatButtonModule } from '@angular/material/button';
import { MatIconModule } from '@angular/material/icon';
import { MatTableModule } from '@angular/material/table';
import { MatProgressSpinnerModule } from '@angular/material/progress-spinner';
import { MatSnackBarModule, MatSnackBar } from '@angular/material/snack-bar';
import { Router } from '@angular/router';
import { DocumentsService, DocumentPayload } from './documents.service';

export interface Document {
  id: number;
  name: string;
  status: string;
  company: string;
  created_at: string;
  analysis_summary?: string;
  signers: any[];
}

@Component({
  selector: 'app-documents',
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
  templateUrl: './documents.component.html'
})
export class DocumentsComponent implements OnInit {
  documents: Document[] = [];
  loading = false;
  displayedColumns: string[] = ['name', 'company', 'status', 'created_at', 'actions'];

  constructor(
    private docsSvc: DocumentsService,
    private router: Router,
    private snackBar: MatSnackBar
  ) {}

  ngOnInit() {
    this.refresh();
  }

  refresh() {
    this.loading = true;
    this.docsSvc.list().subscribe({
      next: (data: any) => { 
        this.documents = data.results || data; 
        this.loading = false; 
      },
      error: (error) => { 
        this.snackBar.open('Falha ao carregar documentos', 'Fechar', { duration: 3000 });
        this.loading = false; 
        console.error('Error loading documents:', error);
      }
    });
  }

  createDocument() {
    this.router.navigate(['/documents/create']);
  }

  viewDocument(id: number) {
    this.router.navigate(['/documents', id]);
  }

  deleteDocument(id: number) {
    if (confirm('Tem certeza que deseja excluir este documento?')) {
      this.docsSvc.delete(id).subscribe({
        next: () => {
          this.snackBar.open('Documento excluído com sucesso', 'Fechar', { duration: 3000 });
          this.refresh();
        },
        error: (error) => {
          this.snackBar.open('Falha ao excluir documento', 'Fechar', { duration: 3000 });
          console.error('Error deleting document:', error);
        }
      });
    }
  }

  reanalyzeDocument(id: number) {
    this.docsSvc.reanalisar(id).subscribe({
      next: () => {
        this.snackBar.open('Reanálise iniciada com sucesso', 'Fechar', { duration: 3000 });
        this.refresh();
      },
      error: (error) => {
        this.snackBar.open('Falha ao iniciar reanálise', 'Fechar', { duration: 3000 });
        console.error('Error reanalyzing document:', error);
      }
    });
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
