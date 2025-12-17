import { Component, OnInit } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormBuilder, FormGroup, Validators, ReactiveFormsModule, FormArray } from '@angular/forms';
import { MatCardModule } from '@angular/material/card';
import { MatFormFieldModule } from '@angular/material/form-field';
import { MatInputModule } from '@angular/material/input';
import { MatButtonModule } from '@angular/material/button';
import { MatSelectModule } from '@angular/material/select';
import { MatProgressSpinnerModule } from '@angular/material/progress-spinner';
import { MatSnackBarModule, MatSnackBar } from '@angular/material/snack-bar';
import { MatIconModule } from '@angular/material/icon';
import { Router } from '@angular/router';
import { DocumentsService, DocumentPayload, SignerData } from './documents.service';
import { CompaniesService } from '../companies/companies.service';

export interface Company {
  id: number;
  name: string;
  api_token?: string;
}

@Component({
  selector: 'app-create-document',
  standalone: true,
  imports: [
    CommonModule,
    ReactiveFormsModule,
    MatCardModule,
    MatFormFieldModule,
    MatInputModule,
    MatButtonModule,
    MatSelectModule,
    MatProgressSpinnerModule,
    MatSnackBarModule,
    MatIconModule
  ],
  templateUrl: './create-document.component.html'
})
export class CreateDocumentComponent implements OnInit {
  documentForm: FormGroup;
  companies: Company[] = [];
  loading = false;
  submitting = false;

  constructor(
    private fb: FormBuilder,
    private docsSvc: DocumentsService,
    private companiesSvc: CompaniesService,
    private router: Router,
    private snackBar: MatSnackBar
  ) {
    this.documentForm = this.fb.group({
      name: ['', Validators.required],
      company: ['', Validators.required],
      pdf_url: ['', Validators.required],
      signers: this.fb.array([
        this.createSignerFormGroup()
      ])
    });
  }

  ngOnInit() {
    this.loadCompanies();
  }

  createSignerFormGroup(): FormGroup {
    return this.fb.group({
      name: ['', Validators.required],
      email: ['', [Validators.required, Validators.email]]
    });
  }

  get signersArray(): FormArray {
    return this.documentForm.get('signers') as FormArray;
  }

  addSigner() {
    this.signersArray.push(this.createSignerFormGroup());
  }

  removeSigner(index: number) {
    if (this.signersArray.length > 1) {
      this.signersArray.removeAt(index);
    }
  }

  loadCompanies() {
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

  onSubmit() {
    if (this.documentForm.valid) {
      const formData = this.documentForm.value;
      
      // Validações adicionais
      if (!formData.company) {
        this.snackBar.open('Selecione uma empresa', 'Fechar', { duration: 3000 });
        return;
      }
      
      if (!formData.signers || formData.signers.length === 0) {
        this.snackBar.open('Adicione pelo menos um signatário', 'Fechar', { duration: 3000 });
        return;
      }
      
              // Verificar se todos os signatários têm nome e email
              const invalidSigners = formData.signers.filter((s: SignerData) => !s.name || !s.email);
      if (invalidSigners.length > 0) {
        this.snackBar.open('Todos os signatários devem ter nome e email', 'Fechar', { duration: 3000 });
        return;
      }
      
      this.submitting = true;
      
      const payload: DocumentPayload = {
        name: formData.name.trim(),
        company: parseInt(formData.company),
        pdf_url: formData.pdf_url?.trim() || undefined,
        signers: formData.signers
      };

      this.docsSvc.create(payload).subscribe({
        next: (response) => {
          this.submitting = false;
          this.snackBar.open('Documento criado com sucesso!', 'Fechar', { duration: 3000 });
          this.router.navigate(['/documents']);
        },
        error: (error) => {
          this.submitting = false;
          console.error('Error creating document:', error);
          
          // Mostrar erro específico
          let errorMessage = 'Erro ao criar documento';
          
          if (error.error) {
            if (error.error.detail) {
              errorMessage = error.error.detail;
            } else if (error.error.non_field_errors) {
              errorMessage = error.error.non_field_errors[0];
            } else if (error.error.signers) {
              errorMessage = `Erro nos signatários: ${error.error.signers[0]}`;
            } else if (error.error.company) {
              errorMessage = `Erro na empresa: ${error.error.company[0]}`;
            } else if (error.error.name) {
              errorMessage = `Erro no nome: ${error.error.name[0]}`;
            } else if (error.error.pdf_url) {
              errorMessage = `Erro na URL do PDF: ${error.error.pdf_url[0]}`;
            }
          }
          
          this.snackBar.open(errorMessage, 'Fechar', { duration: 5000 });
        }
      });
    } else {
      this.snackBar.open('Por favor, preencha todos os campos obrigatórios', 'Fechar', { duration: 3000 });
    }
  }

  cancel() {
    this.router.navigate(['/documents']);
  }
}
