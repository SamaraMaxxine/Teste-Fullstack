import { TestBed } from '@angular/core/testing';
import { HttpClientTestingModule } from '@angular/common/http/testing';
import { DocumentsService } from './documents.service';

describe('DocumentsService', () => {
  let service: DocumentsService;

  beforeEach(() => {
    TestBed.configureTestingModule({
      imports: [HttpClientTestingModule],
      providers: [DocumentsService]
    });
    service = TestBed.inject(DocumentsService);
  });

  it('should be created', () => {
    expect(service).toBeTruthy();
  });

  it('should have list method', () => {
    expect(service.list).toBeDefined();
  });

  it('should have create method', () => {
    expect(service.create).toBeDefined();
  });

  it('should have update method', () => {
    expect(service.update).toBeDefined();
  });

  it('should have delete method', () => {
    expect(service.delete).toBeDefined();
  });

  it('should have reanalisar method', () => {
    expect(service.reanalisar).toBeDefined();
  });

  it('should have getAnalysis method', () => {
    expect(service.getAnalysis).toBeDefined();
  });
});
