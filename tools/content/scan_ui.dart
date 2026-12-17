// Run with analyzer 8.4 from a standalone tools directory.
import 'dart:convert';
import 'dart:io';
import 'package:analyzer/dart/analysis/utilities.dart';
import 'package:analyzer/dart/ast/ast.dart';
import 'package:analyzer/dart/ast/visitor.dart';
final result=<Map<String,Object>>[];
class Strings extends RecursiveAstVisitor<void>{
 final String path;
 final String source;
 Strings(this.path,this.source);
 void record(StringLiteral n,String value,List<String> args){
   if(!RegExp('[a-zA-ZÀ-ÿ]').hasMatch(value))return;
   AstNode? p=n.parent;
   bool nested=false;
   String field='';
   bool constant=false;
   String target='';
   while(p!=null && p is! Statement && p is! FunctionBody){
     if(p is InterpolationExpression)nested=true;
     if(p is NamedExpression && field.isEmpty)field=p.name.label.name;
     if(p is InstanceCreationExpression || p is MethodInvocation){
       final name=p is MethodInvocation?p.methodName.name:(p as InstanceCreationExpression).constructorName.type.toSource();
       if(target.isEmpty)target=name;
       if(p is InstanceCreationExpression && p.keyword?.lexeme=='const')constant=true;
     }
     if(p is TypedLiteral && p.constKeyword!=null)constant=true;
     if(p is VariableDeclarationList && p.isConst)constant=true;
     p=p.parent;
   }
   result.add({'p':path,'v':value,'a':args,'i':n.offset,'j':n.end,'t':target,'f':field,'n':nested,'c':constant,'parent':n.parent.runtimeType.toString()});
 }
 @override void visitSimpleStringLiteral(SimpleStringLiteral n){record(n,n.value,[]);}
 @override void visitAdjacentStrings(AdjacentStrings n){
   if(n.stringValue!=null)record(n,n.stringValue!,[]);
   super.visitAdjacentStrings(n);
 }
 @override void visitStringInterpolation(StringInterpolation n){
   final args=<String>[];
   final text=StringBuffer();
   for(final e in n.elements){
     if(e is InterpolationString)text.write(e.value);
     if(e is InterpolationExpression){text.write('{'+args.length.toString()+'}');args.add(source.substring(e.expression.offset,e.expression.end));}
   }
   record(n,text.toString(),args);
   super.visitStringInterpolation(n);
 }
}
void main(List<String> args){
 for(final base in args.skip(1)){
 for(final f in Directory(base).listSync(recursive:true).whereType<File>().where((e)=>e.path.endsWith('.dart'))){
 final src=f.readAsStringSync();
 parseString(content:src,throwIfDiagnostics:false).unit.accept(Strings(f.path,src));
 }}
 File(args.first).writeAsStringSync(jsonEncode(result));
}
